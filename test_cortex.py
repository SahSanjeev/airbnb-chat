from snowflake.snowpark import Session
import streamlit as st

# Load secrets and connect
session = Session.builder.configs(st.secrets['connections']['snowflake']).create()

print('Testing basic Cortex functions...')
try:
    # Test basic Cortex function
    result = session.sql('SELECT SNOWFLAKE.CORTEX.COMPLETE("llama2-7b-chat", "Hello")').collect()
    print('✅ Cortex functions are available')
    print(f'Result: {result}')
except Exception as e:
    print(f'Cortex test failed: {e}')

print('\nChecking available functions...')
try:
    functions = session.sql('SHOW FUNCTIONS LIKE "%CORTEX%"').collect()
    for func in functions[:10]:
        print(f'Function: {func["name"]} - {func["kind"]}')
except Exception as e:
    print(f'Error: {e}')
