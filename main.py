from database.db          import create_user_table
from database.product_db  import create_product_table
from database.health_db   import create_table as create_health_table
from database.service_db  import create_tables as create_service_tables
from database.cart_db     import create_tables as create_cart_tables
from database.pet_db      import create_table as create_pet_table
from gui.login            import login_screen


if __name__ == "__main__":
    create_user_table()
    create_product_table()
    create_health_table()
    create_service_tables()
    create_cart_tables()
    create_pet_table()

    login_screen()
