// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract CyberThreat {

    struct Threat {
        string pid;
        string prediction;
        string src_ip;
        string dst_ip;
    }

    Threat[] public threats;

    function addThreat(
        string memory _pid,
        string memory _prediction,
        string memory _src_ip,
        string memory _dst_ip
    ) public {

        threats.push(
            Threat(
                _pid,
                _prediction,
                _src_ip,
                _dst_ip
            )
        );
    }

    function getThreat(uint index) public view returns(
        string memory,
        string memory,
        string memory,
        string memory
    ){

        Threat memory t = threats[index];

        return(
            t.pid,
            t.prediction,
            t.src_ip,
            t.dst_ip
        );
    }

    function getCount() public view returns(uint){

        return threats.length;

    }

}