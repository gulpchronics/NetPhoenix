
from netmiko import ConnectHandler
from getpass import getpass
import logging
import time
import re

# ---------------- CONFIGURATION ----------------

CHECK_INTERVAL = 10
INTERFACE = "eth0"

# ---------------- LOGGING ----------------

logging.basicConfig(
    filename="netphoenix.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

console = logging.StreamHandler()
console.setLevel(logging.INFO)
console.setFormatter(
    logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
)

logging.getLogger().addHandler(console)

# ---------------- ROUTER DETAILS ----------------

password = getpass("Enter VyOS password: ")

routers = [
    {
        "name": "R1",
        "device_type": "vyos",
        "host": "192.168.135.200",
        "username": "vyos",
        "password": password,
        "recover": True
    },
    {
        "name": "R2",
        "device_type": "vyos",
        "host": "192.168.135.201",
        "username": "vyos",
        "password": password,
        "recover": False
    }
]

# ---------------- INTERFACE STATUS ----------------

def get_interface_status(output):

    if re.search(r"\bstate\s+UP\b", output, re.IGNORECASE):
        return "UP"

    if re.search(r"\bstate\s+DOWN\b", output, re.IGNORECASE):
        return "DOWN"

    if re.search(r"<[^>]*\bUP,LOWER_UP\b[^>]*>", output, re.IGNORECASE):
        return "UP"

    if re.search(r"<[^>]*\bDOWN\b[^>]*>", output, re.IGNORECASE):
        return "DOWN"

    return "UNKNOWN"


# ---------------- AUTOMATED RECOVERY ----------------

def recover_interface(connection, router):

    logging.info("Starting automated recovery on %s", router["name"])

    try:
        recovery_output = connection.send_config_set([
            f"delete interfaces ethernet {INTERFACE} disable",
            "commit",
            "save"
        ])

        logging.info("Recovery command output:\n%s", recovery_output)

        # Ensure we are in operational mode before verification
        if connection.check_config_mode():
            connection.exit_config_mode()

        # Allow the interface to come back up
        time.sleep(3)

        # Verify interface status
        verify_output = connection.send_command(
            f"show interfaces ethernet {INTERFACE}",
            read_timeout=15
        )

        logging.info("Recovery verification output:\n%s", verify_output)

        status = get_interface_status(verify_output)

        if status == "UP":
            logging.info(
                "SUCCESS: %s %s has been restored!",
                router["name"],
                INTERFACE
            )
            return True

        logging.error(
            "Recovery unsuccessful: %s %s is still %s",
            router["name"],
            INTERFACE,
            status
        )

        return False

    except Exception:
        logging.exception(
            "Automated recovery failed on %s",
            router["name"]
        )
        return False


# ---------------- ROUTER MONITORING ----------------

def monitor_router(router):

    connection = None

    logging.info(
        "Checking %s (%s)",
        router["name"],
        router["host"]
    )

    try:
        connection = ConnectHandler(
            device_type=router["device_type"],
            host=router["host"],
            username=router["username"],
            password=router["password"],
            port=22,
            conn_timeout=10,
            auth_timeout=10,
            banner_timeout=10,
            fast_cli=False
        )

        logging.info("%s: SSH connection successful", router["name"])

        output = connection.send_command(
            f"show interfaces ethernet {INTERFACE}",
            read_timeout=15
        )

        status = get_interface_status(output)

        if status == "UP":

            logging.info(
                "%s: %s is UP. No recovery needed.",
                router["name"],
                INTERFACE
            )

        elif status == "DOWN":

            logging.warning(
                "ALERT: %s %s is DOWN!",
                router["name"],
                INTERFACE
            )

            if router["recover"]:

                logging.info(
                    "Automated recovery enabled for %s",
                    router["name"]
                )

                recover_interface(connection, router)

            else:

                logging.warning(
                    "%s: Monitoring only. Automatic recovery is disabled.",
                    router["name"]
                )

        else:

            logging.warning(
                "%s: Unable to determine %s status",
                router["name"],
                INTERFACE
            )

    except Exception:

        logging.exception(
            "%s: Router monitoring failed",
            router["name"]
        )

    finally:

        if connection:
            connection.disconnect()


# ---------------- MAIN MONITORING LOOP ----------------

if __name__ == "__main__":

    logging.info("========== NetPhoenix Started ==========")

    try:

        while True:

            logging.info("Starting monitoring cycle...")

            for router in routers:
                monitor_router(router)

            logging.info(
                "Monitoring cycle completed. Next check in %s seconds.",
                CHECK_INTERVAL
            )

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:

        logging.warning("Monitoring stopped by user")

    finally:

        logging.info("========== NetPhoenix Finished ==========")
