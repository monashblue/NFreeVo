import hashlib
from qdapp.db.connection import connect_db, initialize_schema
from qdapp.services.coding import add_coding, uncode

def test_add_and_uncode_are_atomic(tmp_path):
    path = str(tmp_path / "p.qdaproj")
    conn = connect_db(path)
    initialize_schema(conn)
    with conn:
        conn.execute("INSERT INTO project(id,title) VALUES(1,'test')")
        conn.execute("INSERT INTO document(name,source_format,original_name,content,content_length,content_sha256) VALUES(?,?,?,?,?,?)",
                     ("d","txt","d.txt","abcdefghij",10,hashlib.sha256(b"abcdefghij").hexdigest()))
        conn.execute("INSERT INTO code(name,color) VALUES('x','#fff')")
    add_coding(conn,1,1,0,10)
    uncode(conn,1,1,3,7)
    rows = conn.execute("SELECT start_index,end_index FROM coding ORDER BY start_index").fetchall()
    assert [(r[0],r[1]) for r in rows] == [(0,3),(7,10)]
    conn.close()
