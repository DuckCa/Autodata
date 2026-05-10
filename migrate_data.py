import json
import os

FILE_PATH = "output/autodata_finetune_dataset.jsonl"
TEMP_PATH = "output/autodata_finetune_dataset_temp.jsonl"

def migrate():
    if not os.path.exists(FILE_PATH):
        print("No existing dataset found. Nothing to migrate.")
        return

    count = 0
    with open(FILE_PATH, 'r', encoding='utf-8') as f_in, \
         open(TEMP_PATH, 'w', encoding='utf-8') as f_out:

        for line in f_in:
            record = json.loads(line)
            ref_ans = record.get("reference_answer", "")

            # Parse JSON to replace safely at object level
            try:
                data = json.loads(ref_ans)
                changed = False
                for variant in data.get("content_variants", []):
                    if "version" in variant:
                        variant["type"] = variant.pop("version")
                        changed = True
                if changed:
                    record["reference_answer"] = json.dumps(data, ensure_ascii=False)
                    count += 1
            except json.JSONDecodeError:
                # Fallback: string replace if JSON parsing fails
                if '"version":' in ref_ans:
                    record["reference_answer"] = ref_ans.replace('"version":', '"type":')
                    count += 1

            f_out.write(json.dumps(record, ensure_ascii=False) + "\n")

    os.replace(TEMP_PATH, FILE_PATH)
    print(f"Migration complete. Fixed {count} records.")

if __name__ == "__main__":
    migrate()
