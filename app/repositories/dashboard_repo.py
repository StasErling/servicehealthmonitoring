from sqlalchemy import text


class DashboardRepository:
    def __init__(self, db):
        self.db = db

    async def get_machines(self, machine_id=None):
        # LEFT JOIN оставляет в списке машины и проверки без результатов.
        query = """
            WITH latest AS (
                SELECT DISTINCT ON (machine_id, check_id)
                       machine_id, check_id, status, comment, timestamp
                FROM check_results
                WHERE check_id IS NOT NULL AND status IS NOT NULL
                ORDER BY machine_id, check_id, timestamp DESC, id DESC
            )
            SELECT m.id, m.hostname, m.last_seen, c.type, c.config,
                   r.status, r.comment, r.timestamp
            FROM machines m
            LEFT JOIN config c ON c.machine_id = m.id
            LEFT JOIN latest r ON r.machine_id = m.id
                              AND r.check_id = c.config->>'check_id'
        """
        params = {}
        if machine_id is not None:
            query += " WHERE m.id = :machine_id"
            params["machine_id"] = machine_id
        query += " ORDER BY m.id, c.id"
        result = await self.db.execute(text(query), params)
        return result.mappings().all()

    async def get_history(self):
        # В пределах минуты каждая проверка учитывается один раз.
        query = """
            WITH samples AS (
                SELECT DISTINCT ON (date_trunc('minute', timestamp), machine_id, check_id)
                       date_trunc('minute', timestamp) AS minute, status
                FROM check_results
                WHERE timestamp BETWEEN now() - interval '24 hours' AND now()
                  AND check_id IS NOT NULL AND status IS NOT NULL
                ORDER BY minute, machine_id, check_id, timestamp DESC, id DESC
            )
            SELECT minute AS timestamp,
                   count(*) FILTER (WHERE status = 'OK') AS ok,
                   count(*) FILTER (WHERE status = 'FAIL') AS fail,
                   count(*) FILTER (WHERE status = 'ERROR') AS error
            FROM samples
            GROUP BY minute
            ORDER BY minute
        """
        result = await self.db.execute(text(query))
        return result.mappings().all()
