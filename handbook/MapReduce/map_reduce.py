languages = [
    "Python", "Java", "Python", "C",
    "Java", "Python", "C", "Python"
]

def mapper(lang):
    return (lang, 1)


mapper_data = [mapper(lng) for lng in languages]

print(mapper_data) # Map Phase done

# Shaffle and sort

group_data = {}

for key, value in mapper_data:
    group_data.setdefault(key, []).append(value)

print(group_data)



# Next Step Reduce

def reducer(val):
    return sum(val)


final_resul = {
    key: reducer(value) for key, value in group_data.items()
}


print(final_resul)