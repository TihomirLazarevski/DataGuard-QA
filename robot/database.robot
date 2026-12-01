*** Settings ***
Library    Process
*** Test Cases ***
Demo Database Rules Pass
    ${result}=    Run Process    python    -m    dataguard    demo.db    rules.json
    Should Be Equal As Integers    ${result.rc}    0
