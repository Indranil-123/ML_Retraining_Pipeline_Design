from hdbcli import dbapi

try:
    conn = dbapi.connect(
        address="45abb34c-b8ba-406a-8c9c-5ef5ee6b134b.hna1.prod-us10.hanacloud.ondemand.com",
        port=443,
        user="DBADMIN",
        password="Codegod60801",
        encrypt=True,
        sslValidateCertificate=True
    )

    print("✅ Connected to SAP HANA successfully")

    cursor = conn.cursor()
    cursor.execute("SELECT CURRENT_TIMESTAMP FROM DUMMY")
    result = cursor.fetchone()
    print("DB response:", result)

    cursor.close()
    conn.close()

except dbapi.Error as e:
    print("❌ Connection failed")
    print("Error:", e)