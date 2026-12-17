def read_in(path):
    with open(path, "r", encoding="utf-8") as f:
        reads = [line.strip() for line in f]
    return reads