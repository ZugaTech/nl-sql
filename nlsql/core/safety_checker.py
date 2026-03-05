import re
from typing import Tuple

class SafetyChecker:
    @staticmethod
    def check_sql(sql: str) -> Tuple[bool, str, str]:
        """Checks SQL for dangerous patterns.
        Returns: (is_safe, reason, severity)
        """
        sql_upper = sql.upper()

        # Block destructive commands
        blocked_patterns = [
            (r"\bDROP\b", "DROP is strictly forbidden"),
            (r"\bTRUNCATE\b", "TRUNCATE is strictly forbidden"),
            (r"\bDELETE\b(?!.*WHERE)", "DELETE without a WHERE clause is blocked"),
            (r"\bUPDATE\b(?!.*WHERE)", "UPDATE without a WHERE clause is blocked"),
            (r";", "Multiple SQL statements are not allowed"),
            (r"\bGRANT\b", "Permissions changes are blocked"),
            (r"\bREVOKE\b", "Permissions changes are blocked"),
            (r"\bALTER\b", "Schema changes are blocked"),
        ]

        for pattern, reason in blocked_patterns:
            if re.search(pattern, sql_upper):
                return False, reason, "block"

        # Warnings (not for blocking now, but for future verification)
        if "DELETE" in sql_upper or "UPDATE" in sql_upper:
            return True, "Destructive command with WHERE clause", "warn"

        return True, "Safe", "ok"
