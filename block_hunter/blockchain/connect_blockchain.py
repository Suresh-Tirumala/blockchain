import json
import os

try:
    from web3 import Web3, HTTPProvider
except ImportError:
    Web3 = None
    HTTPProvider = None


contract = None
web3 = None


def _blockchain_enabled():
    return os.getenv("ENABLE_BLOCKCHAIN", "").lower() in {"1", "true", "yes"}


def getContract():

    global contract, web3

    if contract is not None and web3 is not None:
        return contract

    if not _blockchain_enabled():
        return None

    if Web3 is None or HTTPProvider is None:
        print("Blockchain disabled: web3 is not installed.")
        return None

    # Ganache RPC
    blockchain_address = os.getenv("BLOCKCHAIN_RPC_URL", 'http://127.0.0.1:7545')

    try:
        web3 = Web3(HTTPProvider(blockchain_address))

        is_connected = getattr(web3, "is_connected", None)
        if callable(is_connected):
            connected = is_connected()
        else:
            connected = web3.isConnected()

        if not connected:
            raise ConnectionError("Unable to reach blockchain RPC.")

        accounts = web3.eth.accounts
        if not accounts:
            raise RuntimeError("No blockchain accounts are available.")

        try:
            web3.eth.default_account = accounts[0]
        except AttributeError:
            web3.eth.defaultAccount = accounts[0]

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        compiled_contract_path = os.path.join(BASE_DIR, "contract_abi.json")

        deployed_contract_address = os.getenv(
            "BLOCKCHAIN_CONTRACT_ADDRESS",
            "0x4200cf3456cDAd313c79c13ABa0F6107D3833f90",
        )

        with open(compiled_contract_path) as file:
            contract_json = json.load(file)
            contract_abi = contract_json

        contract = web3.eth.contract(
            address=deployed_contract_address,
            abi=contract_abi
        )
        return contract
    except Exception as exc:
        contract = None
        web3 = None
        print("Blockchain disabled:", exc)
        return None


def store_threat(pid, prediction, src_ip, dst_ip):

    current_contract = getContract()
    if current_contract is None or web3 is None:
        print("Blockchain unavailable, skipping threat storage.")
        return False

    try:

        tx = current_contract.functions.addThreat(
            str(pid),
            str(prediction),
            str(src_ip),
            str(dst_ip)
        ).transact()

        wait_for_receipt = getattr(web3.eth, "wait_for_transaction_receipt", None)
        if callable(wait_for_receipt):
            wait_for_receipt(tx)
        else:
            web3.eth.waitForTransactionReceipt(tx)

        print("Blockchain transaction successful")
        return True

    except Exception as e:

        print("Blockchain Error:", e)
        return False
