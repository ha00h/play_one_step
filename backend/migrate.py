import pymysql
sql = open('../db/schema.sql', encoding='utf-8').read()
tail = 'CREATE TABLE IF NOT EXISTS inquiry' + sql.split('CREATE TABLE IF NOT EXISTS inquiry', 1)[1]
c = pymysql.connect(host='127.0.0.1', port=3308, user='hanpan',
                    password='hanpan-pass', database='hanpan_shop', autocommit=True)
cur = c.cursor()
for stmt in tail.split(';'):
    if stmt.strip():
        cur.execute(stmt)
print('migrated')
