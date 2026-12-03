from datetime import datetime


PROJECT_NAME = "Gold Trading AI"
SYMBOL = "XAU/USD"


def main():
    print("=" * 40)
    print(PROJECT_NAME)
    print("=" * 40)
    print(f"Market: {SYMBOL}")
    print("Mode: PAPER TRADING")
    print(f"System time: {datetime.now()}")
    print("Status: System initialized")
    print("Real trading: DISABLED")
    print("=" * 40)


if __name__ == "__main__":
    main()
