from hdbcli import dbapi

try:
    conn = dbapi.connect(
        address="",
        port=443,
        user="DBADMIN",
        password="",
        encrypt=True,
        sslValidateCertificate=True
    )

    print("Connected to SAP HANA successfully")

    cursor = conn.cursor()
    cursor.execute("SELECT CURRENT_TIMESTAMP FROM DUMMY")
    result = cursor.fetchone()
    print("DB response:", result)

    cursor.close()
    conn.close()

except dbapi.Error as e:
    print("Connection failed")
    print("Error:", e)