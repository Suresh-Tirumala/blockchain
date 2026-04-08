from web3 import Web3, HTTPProvider
import json
import os

global contract
global web3


def getContract():

    global contract, web3

    # Ganache RPC
    blockchain_address = 'http://127.0.0.1:7545'

    web3 = Web3(HTTPProvider(blockchain_address))

    # Default account
    web3.eth.defaultAccount = web3.eth.accounts[0]

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    compiled_contract_path = os.path.join(BASE_DIR, "contract_abi.json")

    deployed_contract_address = "0x4200cf3456cDAd313c79c13ABa0F6107D3833f90"

    with open(compiled_contract_path) as file:
        contract_json = json.load(file)
        contract_abi = contract_json

    contract = web3.eth.contract(
        address=deployed_contract_address,
        abi=contract_abi
    )

    return contract


# load contract when file runs
contract = getContract()


def store_threat(pid, prediction, src_ip, dst_ip):

    try:

        tx = contract.functions.addThreat(
            str(pid),
            str(prediction),
            str(src_ip),
            str(dst_ip)
        ).transact()

        web3.eth.waitForTransactionReceipt(tx)

        print("Blockchain transaction successful")

    except Exception as e:

        print("Blockchain Error:", e)