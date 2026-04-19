import sqlite3

def preview():
    conn = sqlite3.connect('C:/Users/waiwa/Desktop/Pojects/Parking/parking.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, operator, lot_name, hourly_rate FROM parking_spots LIMIT 10")
    rows = cursor.fetchall()
    
    print("| ID | Operator | Lot Name | Hourly Rate |")
    print("|---|---|---|---|")
    for row in rows:
        rate = f"${row[3]:.2f}" if row[3] is not None else "N/A"
        print(f"| {row[0]} | {row[1]} | {row[2]} | {rate} |")

if __name__ == '__main__':
    preview()
