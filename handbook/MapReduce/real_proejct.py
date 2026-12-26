from collections import defaultdict
import re
import urllib.request

# INPUT: Read online text
url = "https://www.gutenberg.org/cache/epub/1342/pg1342.txt"

with urllib.request.urlopen(url) as response:
    text = response.read().decode("utf-8")

words = re.findall(r"\b[a-zA-Z]+\b", text.lower())

# MAP
mapper_data = list(map(lambda x: (x, 1), words))

# SHUFFLE
group_data = defaultdict(list)

for k, v in mapper_data:
    group_data[k].append(v)

# REDUCE
result = {
    k: sum(v)
    for k, v in group_data.items()
}

# TOP 20 WORDS
top_words = sorted(
    result.items(),
    key=lambda x: x[1],
    reverse=True
)[:20]

print("Total words:", len(words))
print("Unique words:", len(result))
print("\nTop 20 words:")

for word, count in top_words:
    print(word, count)