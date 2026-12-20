from datetime import datetime, timezone

from app.schemas.dashboard import CheckStatus, Dashboard, MachineStatusResponseDto
from app.services.freshness_service import connection, freshness


def build_machines(rows, now):
    machines = {}
    for row in rows:
        machine_id = row["id"]
        if machine_id not in machines:
            machines[machine_id] = MachineStatusResponseDto(
                id=machine_id,
                hostname=row["hostname"],
                last_seen=row["last_seen"],
                connection=connection(row["last_seen"], now),
                checks=[],
            )

        config = row["config"]
        if config is None:
            continue

        interval = int(config.get("interval_sec", 20))
        timeout = int(config.get("stale_after_sec", 3 * interval))
        check = CheckStatus(
            check_id=config["check_id"],
            check_type=row["type"],
            target=config["target"],
            interval_sec=interval,
            stale_after_sec=timeout,
            executed_at=row["timestamp"],
            status=row["status"],
            message=row["comment"] or "",
            freshness=freshness(row["timestamp"], now, timeout),
        )
        machines[machine_id].checks.append(check)

    return list(machines.values())


class DashboardService:
    def __init__(self, repo):
        self.repo = repo

    async def get_all_machines_status(self):
        rows = await self.repo.get_machines()
        return build_machines(rows, datetime.now(timezone.utc))

    async def get_machine_status(self, machine_id):
        rows = await self.repo.get_machines(machine_id)
        if not rows:
            return None
        return build_machines(rows, datetime.now(timezone.utc))[0]

    async def get_dashboard(self):
        machines = await self.get_all_machines_status()
        history = await self.repo.get_history()
        return Dashboard(machines=machines, history=history)
