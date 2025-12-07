from app.core.database import get_session
from app.services.user_service import create_default_user


def main():
	"""Main function to create a default admin user."""
	with get_session() as session:
		create_default_user(session)


if __name__ == "__main__":
	main()
