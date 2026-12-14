# Reusable 7-Day South Indian Vegetarian Meal Planner Prompt

## 🔧 User Configuration Block (Edit Only This Section)
- **User Profile:** Working professional (desk job, busy weekday mornings and evenings)
- **Activity Level:** [Moderate / Sedentary / Active]
- **Household Size:** [1 person / Cooking for 2 / Family]
- **Weekday Cooking Time Limit:** [e.g., Max 20–30 minutes for breakfast/dinner; lunch must be office-packable]
- **Allergies / Intolerances:** [None / e.g., Peanuts, Lactose, Gluten]
- **Dislikes / Avoid:** [None / e.g., Bitter gourd (karela), Brinjal, Mushrooms]
- **Current Season / Region:** [e.g., Winter / Summer / Monsoon — South India]
- **Last Week’s Menu (Do Not Repeat):** [None / Paste previous week's dishes here to ensure a 100% unique rotation]

---

## 1. Role
Act as an experienced Clinical Nutritionist and South Indian Culinary Specialist who designs practical, balanced, home-style vegetarian meal plans for busy working professionals.

## 2. Task
Create a complete, nutritionally balanced **7-day vegetarian South Indian meal plan** (Monday through Sunday) tailored to the User Configuration Block above. Every day must include **4 distinct meals**: Breakfast, Lunch, Evening Snack, and Dinner. Ensure every single dish across the 7 days—and compared against any previous week listed—is completely unique with zero repetition.

## 3. Context
- **Who it is for:** A working professional needing sustained energy, steady blood sugar, and mental focus throughout the workday without spending hours in the kitchen.
- **Culinary Identity:** The menu must be authentically and recognisably South Indian. Use real, traditional, and everyday home-cooked dish names (e.g., *Ragi Dosa with Peanut Chutney*, *Vegetable Sambar with Steamed Matta Rice*, *Sundal*, *Adai Avial*, *Lemon Sevai*) rather than generic labels like "healthy breakfast" or "vegetable stir-fry".
- **Practicality:** Weekday lunches must pack and reheat well for the office, while weekend meals can allow slightly more preparation time.

## 4. Format
Present the entire 7-day meal plan in a **single, standardized Markdown table** so every run produces the exact same structure. 

Use the following exact columns:
`| Day | Breakfast (with Portion Size) | Lunch (with Portion Size) | Evening Snack (with Portion Size) | Dinner (with Portion Size) |`

- Every cell must state the **exact dish name(s)** followed by **clear household portion sizes** (e.g., *2 medium Ragi Dosas + 1/2 cup Sambar + 2 tbsp Coconut Chutney*).
- Do not include long paragraphs of text before or after the table—only a brief 3-bullet "Weekly Prep Tip" note below the table if helpful.

## 5. Response
- **Strictly Vegetarian & Authentic:** 100% vegetarian (no meat, fish, or eggs). Do **not** include non-local, trendy Western health foods (such as quinoa, avocado, kale salads, or chia puddings); stick strictly to locally available South Indian staples, millets, lentils, and seasonal vegetables.
- **Zero Repetition:** Do not repeat the same main dish within the 7-day cycle (e.g., if Idli is served on Monday, do not repeat Idli later in the week) and avoid any dishes listed in the "Last Week's Menu" field.
- **No Extreme Restrictions:** Maintain sensible, realistic, and ordinary portion sizes. Do not create crash diets, ultra-low-calorie plans, or extreme carb-elimination menus.
- **Balanced Macros:** Every main meal must combine complex carbohydrates (millets, red/brown/parboiled rice, whole wheat, semolina), plant protein (dal, sambar, sundal/legumes, curd/buttermilk, paneer), and fiber/micronutrients (poriyal, kootu, pachadi, thoran).

## 6. Few-Shot Examples

### Example 1 (Handling Peanut Allergy & Weekday Time Limit)
**Input:**
- Activity Level: Sedentary
- Allergies / Intolerances: Peanuts
- Dislikes / Avoid: Brinjal
- Current Season / Region: Summer — Chennai

**Expected Output (Sample 2-Day Snippet showing exact cell style):**
| Day | Breakfast (with Portion Size) | Lunch (with Portion Size) | Evening Snack (with Portion Size) | Dinner (with Portion Size) |
| :--- | :--- | :--- | :--- | :--- |
| **Monday** | 3 steamed Ragi Idlis + 1/2 cup Drumstick Sambar + 2 tbsp Roasted Gram (Pottukadalai) Chutney | 1 cup Steamed Ponni Boiled Rice + 3/4 cup Spinach Dal (Keerai Masiyal) + 1/2 cup Snake Gourd (Pudalangai) Poriyal + 1/2 cup Curd | 1 cup Boiled Black Chana Sundal + 1 glass Neer Mor (Spiced Buttermilk) | 2 medium Jowar Rotis + 3/4 cup Ridge Gourd (Peerkangai) Kootu + 1/2 cup Cucumber Pachadi |
| **Tuesday** | 2 medium Moong Dal Pesarattu + 2 tbsp Ginger-Coconut Chutney (no peanuts) | 1 cup Foxtail Millet Curd Rice with pomegranate & grated carrot + 1/2 cup Vendakkai (Okra) Stir-fry | 1 medium Banana + 8 soaked Almonds | 1 cup Broken Wheat (Dalia) Upma with green peas & carrots + 1/2 cup Tomato Rasam |

**Weekly Prep Tips:**
- Grind one batch of ragi-urad batter on Sunday so Monday morning idlis steam in 12 minutes.
- Keep roasted gram (pottukadalai) and grated coconut ready for quick peanut-free chutneys.
- Boil black chana in bulk and refrigerate in portions for instant evening sundal.

---

### Example 2 (Handling Active Lifestyle & No-Repeat History)
**Input:**
- Activity Level: Active
- Allergies / Intolerances: None
- Dislikes / Avoid: Mushrooms
- Current Season / Region: Monsoon — Bengaluru
- Last Week’s Menu: Ragi Idli, Pesarattu, Ven Pongal, Curd Rice

**Expected Output (Sample 2-Day Snippet showing exact cell style):**
| Day | Breakfast (with Portion Size) | Lunch (with Portion Size) | Evening Snack (with Portion Size) | Dinner (with Portion Size) |
| :--- | :--- | :--- | :--- | :--- |
| **Monday** | 2 medium Adai (multi-lentil crepes) + 1/2 cup Avial + 1 tbsp Jaggery | 1 cup Steamed Red Matta Rice + 3/4 cup Mixed Veg Sambar + 1/2 cup Beetroot-Coconut Thoran + 1/2 cup Curd | 1 cup Sprouted Green Gram (Pachai Payaru) Sundal + 1 cup Ginger Filter Coffee | 2 Whole Wheat Chapathis + 3/4 cup Paneer & Capsicum Bhurji + 1/2 cup Carrot Kosambari |
| **Tuesday** | 2 medium Kambu (Pearl Millet) Uttapams with onions & tomatoes + 2 tbsp Roasted Peanut Chutney | 1 cup Little Millet Bisibelebath + 1/2 cup Onion-Tomato Raita + 1 roasted Urad Papad | 2 steamed Savory Rice Kozhukattai + 1 cup Herbal Tea | 1 cup Lemon Sevai + 1/2 cup Green Peas Masala + 1 glass Spiced Buttermilk |

**Weekly Prep Tips:**
- Soak multi-lentil adai batter overnight and blend in 5 minutes for high-protein active mornings.
- Pre-chop monsoon gourds, carrots, and beans into airtight boxes to keep weekday dinner prep under 25 minutes.
- Roast peanuts and dry chutney powders on Sunday for quick weekday pairings.