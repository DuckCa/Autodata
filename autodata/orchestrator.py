import os
from datetime import datetime, timezone
from .agents import AutodataAgents
from .evaluator import calculate_scores, accept_reject_logic, build_feedback, deterministic_word_count_check, deterministic_language_check
from .storage import save_checkpoint, load_checkpoint, clear_checkpoint, append_to_jsonl

MAX_ROUNDS = 30
TARGET_SUCCESS = 9

def process_document(doc_id: str, source_doc: str, use_fixtures: bool = False, bypass_qv: bool = False):
    """
    Main pipeline loop for one source document.
    """
    print(f"Start processing document: {doc_id}")
    if bypass_qv:
        print("[Warning] Quality Verifier is BYPASSED — for testing only!")
    agents = AutodataAgents(use_fixtures=use_fixtures)
    
    start_round, state = load_checkpoint(doc_id)
    rejection_history = state.get("rejection_history", [])
    # [FIX 1] Đưa accepted_count ra ngoài và đọc từ checkpoint
    accepted_count = state.get("accepted_count", 0)
    accepted_history = state.get("accepted_history", [])
    
    for round_num in range(start_round, MAX_ROUNDS + 1):
        print(f"\n--- Round {round_num}/{MAX_ROUNDS} (Success: {accepted_count}/{TARGET_SUCCESS}) ---")
        feedback = build_feedback(rejection_history, accepted_history)
        
        # Step 1: Challenger
        print("[Challenger] Generating question and context summary...")
        q_data = agents.generate_question(source_doc, feedback)
        question = q_data.get("question", "")
        rubric = q_data.get("rubric", [])
        challenger_context = q_data.get("context", "")
        
        if not question or not challenger_context:
            print("[Error] Failed to generate question or context. Retrying...")
            rejection_history.append({"round": round_num, "reason": "empty_question_or_context", "rejected_question": ""})
            save_checkpoint(doc_id, round_num + 1, {"rejection_history": rejection_history, "accepted_count": accepted_count, "accepted_history": accepted_history})
            continue
            
        print(f"Question: {question}")
        print(f"Context (Challenger-generated): {str(challenger_context)[:120]}...")
        
        # Step 2: Quality Verifier
        if bypass_qv:
            v_data = {"status": "accept", "reason": ""}
        else:
            print("[Verifier] Verifying...")
            v_data = agents.verify_question(challenger_context, question)
            
        if v_data.get("status") == "reject":
            reason = v_data.get("reason", "unknown")
            print(f"[Rejected] QV reject: {reason}")
            rejection_history.append({"round": round_num, "reason": reason, "rejected_question": question})
            save_checkpoint(doc_id, round_num + 1, {"rejection_history": rejection_history, "accepted_count": accepted_count, "accepted_history": accepted_history})
            continue
            
        # Step 3: Weak Solvers
        print("[Weak Solver] Solving (2 times, no context)...")
        w1 = agents.generate_weak_answer(question)
        w2 = agents.generate_weak_answer(question)
        
        # Step 4: Strong Solver
        print("[Strong Solver] Solving with context...")
        strong_ans = agents.generate_strong_answer(question, context=source_doc, rubric=rubric)
        
        # Step 5: Combined Judge
        print("[Judge] Scoring...")
        j_data = agents.judge_answers(question, rubric, w1, w2, strong_ans, context=challenger_context)
        
        # Step 6: Evaluator
        scores = calculate_scores(j_data)
        print(f"[Scores] Weak: {scores['weak_score']}, Strong: {scores['strong_score']}, Gap: {scores['gap']}")
        
        # Deterministic checks (word count and language) BEFORE accept/reject logic
        pass_wc, reason_wc = deterministic_word_count_check(question, strong_ans)
        pass_lang, reason_lang = deterministic_language_check(source_doc, strong_ans)
        
        if not pass_wc:
            is_accepted, reason = False, reason_wc
        elif not pass_lang:
            is_accepted, reason = False, reason_lang
        else:
            is_accepted, reason = accept_reject_logic(scores)
        
        if is_accepted:
            accepted_count += 1
            accepted_history.append(question)
            print(f"[Success] Question met the standards! ({accepted_count}/{TARGET_SUCCESS})")
            
            entry = {
                "source_doc": doc_id,
                "question": question,
                "context": challenger_context,
                "reference_answer": strong_ans,
                "rubric": rubric,
                "weak_score": scores["weak_score"],
                "strong_score": scores["strong_score"],
                "gap": scores["gap"],
                "rounds_needed": round_num,
                "rejection_history": rejection_history,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            append_to_jsonl(entry)
            
            # [FIX 2] Xử lý khi thành công
            if accepted_count >= TARGET_SUCCESS:
                clear_checkpoint(doc_id) # Chỉ xóa file save khi đã đủ 3 data
                return True
            else:
                # Nếu chưa đủ 3, reset lịch sử thất bại để làm bản ghi mới ko bị nhiễu
                rejection_history = [] 
                save_checkpoint(doc_id, round_num + 1, {"rejection_history": rejection_history, "accepted_count": accepted_count, "accepted_history": accepted_history})
                
        else:
            print(f"[Rejected] Evaluator reject: {reason}")
            rejection_history.append({
                "round": round_num,
                "reason": reason,
                "weak_score": scores["weak_score"],
                "rejected_question": question
            })
            save_checkpoint(doc_id, round_num + 1, {"rejection_history": rejection_history, "accepted_count": accepted_count, "accepted_history": accepted_history})
            
    print(f"[Finished] Processed all rounds. Got {accepted_count} successful records for {doc_id}.")
    clear_checkpoint(doc_id)
    return accepted_count > 0
