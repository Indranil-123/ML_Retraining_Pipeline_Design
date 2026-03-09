import sys
import os

sys.path.insert(0,os.path.abspath(__file__))

from data_push.hana_upload import HanaDataUploader



def Upload_CSV():
    file_path = "data_push/datas/airline_ticket_prices_dataset.csv"
    uploader = HanaDataUploader()
    uploader.connect()
    uploader.upload_csv(file_path)
    uploader.close_connection()
    print("Data uploaded successfully")


def main():
    print("=" * 40)
    print("   ML Retraining Pipeline - Main Menu")
    print("=" * 40)
    print("1. Upload Data to HANA")
    print("2. Exit")
    print("=" * 40)

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        Upload_CSV()
    elif choice == "2":
        print("Exiting...")
        sys.exit(0)
    else:
        print("Invalid choice. Please try again.")
        main()

if __name__ == "__main__":
    main()

