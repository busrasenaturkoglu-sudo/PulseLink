from src.extract import extract_record

examples = [
    "Sharp pain in my stomach after lunch, about 7/10, lasted an hour",
    "Merdivenden çikarken göğsüme baski geldi ve nefesim daraldi",
    "My chest itches from a rash",
]

for text in examples:
    print(text)
    print(extract_record(text).model_dump())
    print()