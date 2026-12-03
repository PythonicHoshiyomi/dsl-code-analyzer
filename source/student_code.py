import os

def calculate_total(prices):
    return sum(prices)

def generate_report(results):
    passed = sum(
        1 for item in results
        if item["status"] == "PASS"
    )
    total = len(results)
    print(f"Passed: {passed}/{total}")
    for item in results:
        print(item["rule"], item["status"])


if __name__ == "__main__":
    print(generate_report("status"))