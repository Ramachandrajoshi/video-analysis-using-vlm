import logging
from src.domain.interfaces import NotificationProvider

logger = logging.getLogger(__name__)

class ConsoleNotificationProvider(NotificationProvider):
    def send(self, message: str) -> None:
        # In a real scenario, this could use colored logs or print to a specific dashboard
        print(f"\n[HOUSEKEEPER ALERT] {message}\n")
        logger.info(f"Notification sent: {message}")

class MSTeamsNotificationProvider(NotificationProvider):
    def send(self, message: str) -> None:
        # Placeholder for future extensibility
        logger.warning("MS Teams notification not yet implemented.")
        pass
