
from collections import defaultdict
import re
import pandas as pd
import matplotlib.pyplot as plt

# INPUT DATA
text = """
Big Data is powerful
Big Data is interesting
Python is powerful
Python is easy
"""

words = re.findall(r"\b[a-zA-Z]+\b", text.lower())

print("=" * 40)
print("INPUT DATA")
print("=" * 40)
print(text)


# 1. MAP PHASE
mapper_data = list(map(lambda x: (x, 1), words))

print("\n1. MAP OUTPUT")
print(mapper_data)


# 2. SHUFFLE AND SORT
group_data = defaultdict(list)

for key, value in mapper_data:
    group_data[key].append(value)

print("\n2. SHUFFLE OUTPUT")

for key, values in group_data.items():
    print(f"{key} -> {values}")


# 3. REDUCE PHASE
result = {
    key: sum(values)
    for key, values in group_data.items()
}

print("\n3. REDUCE OUTPUT")

for key, count in result.items():
    print(f"{key} -> {count}")


# 4. DATA ANALYSIS
df = pd.DataFrame(
    result.items(),
    columns=["Word", "Count"]
)

df = df.sort_values("Count", ascending=False)

print("\n4. FINAL DATAFRAME")
print(df)


# 5. VISUALIZATION
df.plot(
    x="Word",
    y="Count",
    kind="bar",
    legend=False,
    title="Word Frequency Analysis"
)

plt.ylabel("Frequency")
plt.xlabel("Words")
plt.tight_layout()
plt.show()
