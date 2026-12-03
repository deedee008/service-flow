from .connection import get_connection

def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS servers (
        server_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL CHECK ( length(trim(name)) > 0))
            """)

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS table_sessions(
            session_id INTEGER PRIMARY KEY,
            table_number INTEGER NOT NULL CHECK (table_number > 0),
            party_size INTEGER NOT NULL CHECK (party_size > 0),
            service_stage TEXT NOT NULL CHECK ( service_stage IN ('just_seated', 'drinks', 'deciding', 'ready_to_order', 'waiting_for_food', 'eating', 'dessert_check', 'closing')),
            seated_at TEXT NOT NULL CHECK (
            -- Check if the text is a valid date and time
            strftime('%Y-%m-%dT%H:%M:%SZ', seated_at, '+0 seconds') IS NOT NULL
            AND
            -- Check if the formatted date matches the original text
            strftime('%Y-%m-%dT%H:%M:%SZ', seated_at, '+0 seconds') = seated_at
            ),
            released_at TEXT CHECK 
                (released_at IS NULL 
                 OR (
                    strftime('%Y-%m-%dT%H:%M:%SZ', released_at, '+0 seconds') IS NOT NULL
                    AND
                    strftime('%Y-%m-%dT%H:%M:%SZ', released_at, '+0 seconds') = released_at
                    AND
                    -- Ensure the table is released at or after the seating time
                    released_at >= seated_at
                    )
                    ),
            server_id INTEGER NOT NULL,
            FOREIGN KEY (server_id) REFERENCES servers(server_id)
        )
        """
    )

    cursor.execute("""
        -- Prevent double seating at the database level by ensuring
        -- that each table has at most one active session,
        -- while preserving the history of previous sessions.
        CREATE UNIQUE INDEX IF NOT EXISTS idx_active_table
        ON table_sessions(table_number)
        WHERE released_at IS NULL;
    """)

    connection.commit()
    connection.close()

if __name__ == '__main__':
    initialize_database()