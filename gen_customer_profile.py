"""
generate_profiles.py
Sinh 111 hồ sơ khách hàng Markdown vào thư mục ./resource/
Phân bổ: 30% Persuadable, 25% Loyalist, 25% Price-Sensitive, 20% At-Risk
"""

import random
from pathlib import Path

# ── Seed để reproducible ──────────────────────────────────────────────────────
random.seed(42)

# ── Thư mục output ────────────────────────────────────────────────────────────
OUTPUT_DIR = Path("resource")
OUTPUT_DIR.mkdir(exist_ok=True)

# ── Tên tiếng Việt ────────────────────────────────────────────────────────────
FIRST_NAMES = [
    "An", "Anh", "Bao", "Binh", "Chi", "Chau", "Dung", "Duong",
    "Dat", "Duc", "Giang", "Ha", "Hai", "Hang", "Hieu", "Hoa",
    "Hoang", "Hung", "Huy", "Huong", "Khanh", "Khoa", "Kien", "Lan",
    "Linh", "Long", "Mai", "Minh", "My", "Nam", "Nga", "Ngan",
    "Nghia", "Ngoc", "Nhung", "Nhu", "Phong", "Phu", "Phuc", "Phuong",
    "Quan", "Quang", "Quynh", "Son", "Tam", "Thanh", "Thanh", "Thao",
    "Thien", "Thu", "Thuy", "Tien", "Tram", "Trung", "Tuan", "Tung",
    "Uyen", "Viet", "Vu", "Xuan", "Yen",
]

LAST_NAMES = [
    "Nguyen", "Tran", "Le", "Pham", "Hoang", "Huynh", "Phan",
    "Vu", "Vo", "Dang", "Bui", "Do", "Ho", "Ngo", "Duong",
    "Ly", "Dinh", "Trinh", "Luu", "Dao",
]

def random_name():
    return f"{random.choice(LAST_NAMES)} {random.choice(FIRST_NAMES)}"

# ── Segments & phân bổ ────────────────────────────────────────────────────────
SEGMENT_DIST = [
    ("Persuadable",    33),   # 30% → 33
    ("Loyalist",       28),   # 25% → 28
    ("Price-Sensitive",28),   # 25% → 28
    ("At-Risk",        22),   # 20% → 22
]  # tổng = 111

# ── Persona Themes (English-First, bundled interests + offer + AOV range) ──
PERSONA_THEMES = {
    "Persuadable": [
        {
            "interests": ("tech & gadgets", "minimalist workspace", "productivity tools"),
            "offer": ("15% off", "Laptops & Tablets"),
            "aov_range": (3_000_000, 8_000_000, 100_000),
        },
        {
            "interests": ("sportswear", "healthy lifestyle", "fitness trackers"),
            "offer": ("20% off", "Smartphones"),
            "aov_range": (1_500_000, 3_500_000, 50_000),
        },
        {
            "interests": ("cooking & culinary", "smart kitchen appliances", "home decor"),
            "offer": ("18% off", "Smart Kitchenware"),
            "aov_range": (2_000_000, 5_000_000, 100_000),
        },
        {
            "interests": ("short getaways", "photography", "mobile accessories"),
            "offer": ("15% off", "Tech Accessories"),
            "aov_range": (1_000_000, 3_000_000, 50_000),
        },
        {
            "interests": ("gaming & esports", "PC peripherals", "entertainment streaming"),
            "offer": ("20% off", "Gaming Chairs & Peripherals"),
            "aov_range": (4_000_000, 10_000_000, 200_000),
        },
        {
            "interests": ("online learning", "premium stationery", "study devices"),
            "offer": ("15% off", "Premium Headphones"),
            "aov_range": (800_000, 2_000_000, 50_000),
        },
    ],
    "Loyalist": [
        {
            "interests": ("skincare routines", "natural beauty", "organic products"),
            "offer": ("VIP Gift Set", "Skin Recovery Serums"),
            "aov_range": (800_000, 2_000_000, 50_000),
        },
        {
            "interests": ("high-end fashion", "luxury accessories", "VIP experiences"),
            "offer": ("Early Access", "Premium Fashion Collection"),
            "aov_range": (5_000_000, 15_000_000, 500_000),
        },
        {
            "interests": ("fine dining & wine", "5-star travel", "wellness spas"),
            "offer": ("Priority VIP Booking", "Partner Fine Dining Restaurants"),
            "aov_range": (3_000_000, 10_000_000, 200_000),
        },
        {
            "interests": ("watches & jewelry", "premium lifestyle", "limited edition collections"),
            "offer": ("Private Event Invitation", "Watches & Jewelry"),
            "aov_range": (2_000_000, 8_000_000, 100_000),
        },
        {
            "interests": ("smart home automation", "premium tech", "home security"),
            "offer": ("Triple Rewards Points", "Smart Home Devices"),
            "aov_range": (10_000_000, 25_000_000, 500_000),
        },
        {
            "interests": ("golf & tennis", "premium sports", "club membership"),
            "offer": ("Early Access", "Premium Sports Equipment"),
            "aov_range": (5_000_000, 15_000_000, 250_000),
        },
        {
            "interests": ("art & design", "handmade products", "sustainable fashion"),
            "offer": ("3-Month VIP Service Package", "Fashion & Design"),
            "aov_range": (3_000_000, 8_000_000, 100_000),
        },
        {
            "interests": ("health & nutrition", "premium supplements", "home medical devices"),
            "offer": ("Member Gift Set", "Functional Foods"),
            "aov_range": (1_500_000, 4_000_000, 50_000),
        },
        {
            "interests": ("books & podcasts", "advanced courses", "personal development"),
            "offer": ("Early Access", "Exclusive Online Courses"),
            "aov_range": (1_000_000, 3_000_000, 50_000),
        },
    ],
    "Price-Sensitive": [
        {
            "interests": ("online shopping", "voucher hunting", "price comparison"),
            "offer": ("30% off", "2-Hour Flash Sale"),
            "aov_range": (200_000, 600_000, 10_000),
        },
        {
            "interests": ("fast food & convenience", "food delivery", "combo deals"),
            "offer": ("Buy 1 Get 1 Free", "Selected Items"),
            "aov_range": (100_000, 300_000, 10_000),
        },
        {
            "interests": ("budget fashion", "thrift outfits", "second-hand clothing"),
            "offer": ("35% off", "First Order"),
            "aov_range": (300_000, 800_000, 20_000),
        },
        {
            "interests": ("budget electronics", "affordable accessories", "refurbished products"),
            "offer": ("$5 Voucher", "Orders over $20"),
            "aov_range": (500_000, 1_500_000, 50_000),
        },
        {
            "interests": ("home entertainment", "budget streaming", "free mobile gaming"),
            "offer": ("40% off", "End-of-Season Clearance"),
            "aov_range": (200_000, 500_000, 10_000),
        },
        {
            "interests": ("home cooking", "affordable ingredients", "budget recipes"),
            "offer": ("25% off + Free Shipping", "All Categories"),
            "aov_range": (300_000, 700_000, 20_000),
        },
        {
            "interests": ("home fitness", "YouTube workouts", "budget gym equipment"),
            "offer": ("Bundle Deal 20% off", "Product Packages"),
            "aov_range": (500_000, 1_200_000, 50_000),
        },
        {
            "interests": ("online English learning", "free learning apps", "discounted courses"),
            "offer": ("15% off", "Language Courses"),
            "aov_range": (500_000, 1_500_000, 50_000),
        },
    ],
    "At-Risk": [
        {
            "interests": ("tech innovations", "startup ecosystems", "emerging trends"),
            "offer": ("20% off Come-back Deal", "All Categories"),
            "aov_range": (1_000_000, 3_000_000, 100_000),
        },
        {
            "interests": ("fashion & style", "trend spotting", "social media influencers"),
            "offer": ("25% off Surprise Offer", "Just for You"),
            "aov_range": (800_000, 2_000_000, 50_000),
        },
        {
            "interests": ("music & arts", "concerts & events", "content creation"),
            "offer": ("15% off + Mystery Gift", "Orders over $50"),
            "aov_range": (1_500_000, 4_000_000, 100_000),
        },
        {
            "interests": ("travel & exploration", "new experiences", "backpacking"),
            "offer": ("30% off Win-back", "Next Purchase"),
            "aov_range": (2_000_000, 5_000_000, 150_000),
        },
        {
            "interests": ("sports & health", "running", "yoga & mindfulness"),
            "offer": ("Exclusive 20% off", "Sports & Wellness"),
            "aov_range": (800_000, 2_500_000, 50_000),
        },
        {
            "interests": ("exotic cuisine", "new restaurants", "food blogging"),
            "offer": ("Reactivation Bonus", "Food & Dining"),
            "aov_range": (1_000_000, 2_500_000, 100_000),
        },
        {
            "interests": ("films & series", "streaming", "reviews & ratings"),
            "offer": ("Come-back Deal 22% off", "Favorite Products"),
            "aov_range": (500_000, 1_500_000, 50_000),
        },
        {
            "interests": ("reading", "critical thinking", "knowledge communities"),
            "offer": ("20% off", "Bestselling Books"),
            "aov_range": (300_000, 1_000_000, 20_000),
        },
    ],
}


# ── Template Markdown ─────────────────────────────────────────────────────────
TEMPLATE = """\
# Customer Profile — {name}

## Identity
- **Name:** {name}
- **Customer ID:** CUST_{cust_id}
- **Segment:** {segment}

## Behavioral Profile
- **Price Sensitivity:** {price_sensitivity}
- **Purchase Frequency:** {freq}x / month
- **Avg Order Value:** {aov:,}đ
- **Last Purchase:** {last_purchase} days ago

## Interests & Lifestyle
- {interest_1}
- {interest_2}
- {interest_3}

## Current Offer Available
- **Type:** {offer_type}
- **Value:** {offer_value}
- **Category:** {offer_category}
- **Expiry:** {expiry} days
"""

PRICE_SENSITIVITY_MAP = {
    "Persuadable":    "High — converts at 15%+ discount, drops off below 10%",
    "Loyalist":       "Low — driven by exclusivity and loyalty rewards, not price",
    "Price-Sensitive":"Very High — primary purchase driver is discount depth",
    "At-Risk":        "Medium — responds to personalized win-back offers",
}

OFFER_TYPE_MAP = {
    "Persuadable":    "Percentage discount",
    "Loyalist":       "Loyalty reward / Exclusive access",
    "Price-Sensitive":"Flash sale / Bundle deal",
    "At-Risk":        "Win-back / Re-engagement offer",
}

# ── Generator ─────────────────────────────────────────────────────────────────
def generate_profile(name: str, segment: str, idx: int) -> str:
    # 1. Chọn 1 Persona Theme đồng nhất cho segment
    theme = random.choice(PERSONA_THEMES[segment])
    interests = theme["interests"]
    offer_value, offer_category = theme["offer"]
    min_aov, max_aov, step = theme["aov_range"]
    aov = random.randrange(min_aov, max_aov + 1, step)

    # 2. Logic phân tầng hành vi
    if segment == "Loyalist":
        freq = round(random.uniform(2.0, 5.0), 1)
        last_purchase = random.randint(2, 10)  # Mua rất thường xuyên
    elif segment == "At-Risk":
        freq = round(random.uniform(0.1, 1.0), 1) # Tần suất thấp
        last_purchase = random.randint(45, 120)   # Đã lâu không mua
    elif segment == "Persuadable":
        freq = round(random.uniform(1.0, 2.5), 1)
        last_purchase = random.randint(10, 30)
    else: # Price-Sensitive
        freq = round(random.uniform(1.0, 3.0), 1)
        last_purchase = random.randint(5, 25)

    # 3. Expiry logic
    if segment == "Price-Sensitive":
        expiry = random.choice([1, 2]) # Flash sale, ép mua ngay
    elif segment == "At-Risk":
        expiry = random.randint(5, 14) # Cho thời gian quay lại
    elif segment == "Loyalist":
        expiry = random.randint(14, 30) # Không áp lực, đặc quyền VIP
    else:  # Persuadable
        expiry = random.randint(3, 7)

    cust_id = f"{random.randint(10000,99999)}_{idx:04d}"
    return TEMPLATE.format(
        name=name,
        cust_id=cust_id,
        segment=segment,
        price_sensitivity=PRICE_SENSITIVITY_MAP[segment],
        freq=freq,
        aov=aov,
        last_purchase=last_purchase,
        interest_1=interests[0].capitalize(),
        interest_2=interests[1].capitalize(),
        interest_3=interests[2].capitalize(),
        offer_type=OFFER_TYPE_MAP[segment],
        offer_value=offer_value,
        offer_category=offer_category,
        expiry=expiry,
    )

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    # Build danh sách (segment, count)
    profiles = []
    for segment, count in SEGMENT_DIST:
        profiles.extend([segment] * count)
    random.shuffle(profiles)

    # Sinh tên không trùng có Safeguard
    used_names = set()
    names = []
    MAX_ATTEMPTS = 5000
    attempts = 0
    while len(names) < 111:
        if attempts > MAX_ATTEMPTS:
            raise RuntimeError("Lỗi: Không đủ tổ hợp tên duy nhất. Hãy thêm tên vào pool!")
        attempts += 1
        n = random_name()
        if n not in used_names:
            used_names.add(n)
            names.append(n)

    generated = {"Persuadable": 0, "Loyalist": 0, "Price-Sensitive": 0, "At-Risk": 0}

    for idx, (name, segment) in enumerate(zip(names, profiles), start=1):
        content = generate_profile(name, segment, idx)
        # Names are already ASCII after Vietnamese normalization; simply replace spaces.
        slug = name.lower().replace(" ", "_")

        filename = OUTPUT_DIR / f"cus_{idx:03d}_{slug}.md"
        filename.write_text(content, encoding="utf-8")
        generated[segment] += 1

        if idx % 20 == 0 or idx == 111:
            print(f"  [{idx:3d}/111] {name:25s} | {segment}")

    print(f"\n✅ Done — 111 profiles saved to ./{OUTPUT_DIR}/")
    print(f"\nPhân bổ thực tế:")
    for seg, count in generated.items():
        pct = count / 111 * 100
        print(f"  {seg:20s}: {count:3d} files ({pct:.1f}%)")

if __name__ == "__main__":
    main()
