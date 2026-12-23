
import mysql.connector
from datetime import date

conn=mysql.connector.connect(
    host='localhost',
    user='root',
    password='Nikipr@202620',
    database='College_Attendance'
)

cur=conn.cursor()

# Create Student Table
cur.execute("""
CREATE TABLE Student_Details(
std_id INT PRIMARY KEY AUTO_INCREMENT,
name VARCHAR(100),
age INT,
gender VARCHAR(10),
course VARCHAR(50),
mobile VARCHAR(15),
email VARCHAR(100),
city VARCHAR(50))
""")

# Create Attendance Table
cur.execute("""
CREATE TABLE Std_Attendance(
attendance_id INT PRIMARY KEY AUTO_INCREMENT,
std_id INT,
attendance_date DATE,
status VARCHAR(10),
UNIQUE(std_id, attendance_date),
FOREIGN KEY(std_id) REFERENCES Student_Details(std_id))
""")

# Insert Student Data
cur.execute("SELECT COUNT(*) FROM Student_Details")

if cur.fetchone()[0]==0:
    query="""
    INSERT INTO Student_Details
    (name, age, gender, course, mobile, email, city)
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    """

    values=[
    ("Nikita",20,"Female","COPA","9000000001","niki1@gmail.com","Prayagraj"),
    ("Priya",19,"Female","AIPA","9000000002","priya@gmail.com","Prayagraj"),
    ("Rahul",21,"Male","COPA","9000000003","rahul@gmail.com","Lucknow"),
    ("Anjali",22,"Female","CSA","9000000004","anjali@gmail.com","Prayagraj"),
    ("Anushka",20,"Female","AIPA","9000000005","anu@gmail.com","Kanpur"),
    ("Neha",19,"Female","COPA","9000000006","neha@gmail.com","Prayagraj"),
    ("Arjun",23,"Male","AIPA","9000000007","arjun@gmail.com","Varanasi"),
    ("Pooja",21,"Female","Cosmetology","9000000008","pooja@gmail.com","Prayagraj"),
    ("Ravi",24,"Male","CSA","9000000009","ravi@gmail.com","Lucknow"),
    ("Sneha",20,"Female","COPA","9000000010","sneha@gmail.com","Prayagraj")
    ]

    cur.executemany(query,values)
    conn.commit()

# Insert Attendance Data
cur.execute("SELECT COUNT(*) FROM Std_Attendance")

if cur.fetchone()[0]==0:
    days=["2026-12-16","2026-12-17","2026-12-18","2026-12-21"]

    absent=[(3,0),(3,1),(5,1),(7,2),(7,3),(9,0),(9,1),(9,2)]

    data=[]

    for sid in range(1,11):
        for j in range(4):
            status="Present"

            if (sid,j) in absent:
                status="Absent"

            data.append((sid,days[j],status))

    cur.executemany("""
    INSERT INTO Std_Attendance
    (std_id, attendance_date, status)
    VALUES (%s,%s,%s)
    """,data)

    conn.commit()


# Get Date
def get_date():
    d=input("Enter date (YYYY-MM-DD) or press Enter for today: ")

    if d=="":
        return date.today()

    return date.fromisoformat(d)


# 1. View Students
def view_students():
    cur.execute("SELECT std_id,name,course FROM Student_Details")

    for r in cur.fetchall():
        print(r[0],r[1],r[2])


# 2. Mark Attendance
def mark_attendance():
    sid=int(input("Enter student id: "))
    d=get_date()

    s=input("Enter P for Present or A for Absent: ").upper()

    if s=="P":
        status="Present"
    elif s=="A":
        status="Absent"
    else:
        print("Wrong input!")
        return

    cur.execute("""
    INSERT INTO Std_Attendance
    (std_id,attendance_date,status)
    VALUES (%s,%s,%s)
    ON DUPLICATE KEY UPDATE status=%s
    """,(sid,d,status,status))

    conn.commit()
    print("Attendance saved!")


# 3. Daily Attendance
def daily_attendance():
    d=get_date()

    cur.execute("""
    SELECT s.std_id,s.name,a.status
    FROM Student_Details s
    JOIN Std_Attendance a
    ON s.std_id=a.std_id
    WHERE a.attendance_date=%s
    """,(d,))

    rows=cur.fetchall()

    if len(rows)==0:
        print("No attendance found")

    for r in rows:
        print(r[0],r[1],r[2])


# 4. Search Attendance
def search_attendance():
    sid=int(input("Enter student id: "))

    cur.execute("""
    SELECT attendance_date,status
    FROM Std_Attendance
    WHERE std_id=%s
    ORDER BY attendance_date
    """,(sid,))

    rows=cur.fetchall()

    if len(rows)==0:
        print("No attendance found")

    for r in rows:
        print(r[0],r[1])


# 5. Attendance Percentage
def percentage():
    sid=int(input("Enter student id: "))

    cur.execute("""
    SELECT s.name,
    SUM(a.status='Present'),
    SUM(a.status='Absent'),
    ROUND(SUM(a.status='Present')*100/COUNT(*),2)
    FROM Student_Details s
    JOIN Std_Attendance a
    ON s.std_id=a.std_id
    WHERE s.std_id=%s
    GROUP BY s.name
    """,(sid,))

    r=cur.fetchone()

    if r is None:
        print("No attendance found")
    else:
        print("Name:",r[0])
        print("Present days:",r[1])
        print("Absent days:",r[2])
        print("Percentage:",r[3])


# 6. Students Below 75%
def below_75():
    cur.execute("""
    SELECT s.std_id,s.name,
    ROUND(SUM(a.status='Present')*100/COUNT(*),2) AS per
    FROM Student_Details s
    JOIN Std_Attendance a
    ON s.std_id=a.std_id
    GROUP BY s.std_id,s.name
    HAVING per<75
    """)

    rows=cur.fetchall()

    if len(rows)==0:
        print("No student below 75%")

    for r in rows:
        print(r[0],r[1],r[2])


# Main Menu
while True:
    print("\n ~ ~ Attendance Management System ~ ~")
    print("1. View students")
    print("2. Mark attendance")
    print("3. Daily attendance")
    print("4. Search attendance by student id")
    print("5. Present, absent days and percentage")
    print("6. Students below 75%")
    print("0. Exit")

    ch=input("Enter your choice: ")

    try:
        if ch=="1":
            view_students()
        elif ch=="2":
            mark_attendance()
        elif ch=="3":
            daily_attendance()
        elif ch=="4":
            search_attendance()
        elif ch=="5":
            percentage()
        elif ch=="6":
            below_75()
        elif ch=="0":
            break
        else:
            print("Wrong choice!")

    except ValueError:
        print("Wrong id or date!")

    except mysql.connector.Error as e:
        print("Error:",e)

cur.close()
conn.close()

print("Program closed!")
