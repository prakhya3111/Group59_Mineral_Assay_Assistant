
from modules.database import get_connection


def get_sample_lot_details(lot_id):
    """Retrieve sample lot information and its samples."""

    conn = get_connection()

    query = """
    SELECT
        sl.lot_id,
        sl.lot_name,
        sl.mineral_type,
        s.sample_id,
        s.collection_date
    FROM sample_lots sl
    LEFT JOIN samples s
        ON sl.lot_id = s.lot_id
    WHERE sl.lot_id = ?
    ORDER BY s.sample_id
    """

    rows = conn.execute(query, (lot_id,)).fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_sample_splits(lot_id):
    """Retrieve all sample splits belonging to a lot."""

    conn = get_connection()

    query = """
    SELECT
        s.sample_id,
        ss.split_id,
        ss.split_type
    FROM sample_lots sl
    JOIN samples s
        ON sl.lot_id = s.lot_id
    JOIN sample_splits ss
        ON s.sample_id = ss.sample_id
    WHERE sl.lot_id = ?
    ORDER BY s.sample_id, ss.split_id
    """

    rows = conn.execute(query, (lot_id,)).fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_lot_certificates(lot_id):
    """Retrieve distinct certificates associated with a lot."""

    conn = get_connection()

    query = """
    SELECT DISTINCT
        c.certificate_id
    FROM sample_lots sl
    JOIN samples s
        ON sl.lot_id = s.lot_id
    JOIN sample_splits ss
        ON s.sample_id = ss.sample_id
    JOIN expected_tests et
        ON ss.split_id = et.split_id
    JOIN certificate_expected_tests cet
        ON et.expected_test_id = cet.expected_test_id
    JOIN certificates c
        ON cet.certificate_id = c.certificate_id
    WHERE sl.lot_id = ?
    ORDER BY c.certificate_id
    """

    rows = conn.execute(query, (lot_id,)).fetchall()
    conn.close()

    return [row["certificate_id"] for row in rows]
