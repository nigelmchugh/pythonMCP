#!/usr/bin/env python3
"""Test script for Plaid API connectivity"""
import os
from dotenv import load_dotenv
from src.plaid_client import PlaidClient
import json


def test_plaid():
    """Test Plaid API authentication and data retrieval"""
    print("Testing Plaid API Connection...")
    print("-" * 50)

    load_dotenv()

    client_id = os.getenv("PLAID_CLIENT_ID")
    secret = os.getenv("PLAID_SECRET")
    access_token = os.getenv("PLAID_ACCESS_TOKEN")

    if not client_id or not secret:
        print("❌ Error: PLAID_CLIENT_ID and PLAID_SECRET must be set")
        print("\nTo get started:")
        print("1. Go to https://dashboard.plaid.com/signup")
        print("2. Create a free account")
        print("3. Get your Client ID and Secret from the Keys page")
        print("4. Create a .env file with your credentials")
        return

    if not access_token:
        print("❌ Error: PLAID_ACCESS_TOKEN not set")
        print("\nTo get a sandbox access token:")
        print("1. Use Plaid's Quickstart or create a Link token")
        print("2. Exchange it for an access token")
        print("3. Add it to your .env file")
        print("\nOr use this helper script: python get_plaid_token.py")
        return

    print(f"Client ID: {client_id[:10]}...")
    print(f"Environment: {os.getenv('PLAID_ENV', 'sandbox')}")
    print()

    try:
        client = PlaidClient()

        # Test getting accounts
        print("1. Testing get_accounts...")
        accounts = client.get_accounts()
        print(f"✅ Successfully retrieved {len(accounts)} accounts")
        for acc in accounts:
            print(f"   - {acc['name']} ({acc['type']}/{acc['subtype']})")
            print(f"     Balance: ${acc['balances']['current']}")
        print()

        # If accounts exist, test getting details
        if accounts and len(accounts) > 0:
            account_id = accounts[0]['account_id']
            account_name = accounts[0]['name']

            print(f"2. Testing get_account_details for '{account_name}'...")
            details = client.get_account_details(account_id)
            print(f"✅ Account details:")
            print(f"   {json.dumps(details, indent=2)}")
            print()

            print(f"3. Testing get_account_balance for '{account_name}'...")
            balance = client.get_account_balance(account_id)
            print(f"✅ Balance: ${balance['current']}")
            if balance.get('available'):
                print(f"   Available: ${balance['available']}")
            print()

            print(f"4. Testing get_account_transactions for '{account_name}'...")
            transactions = client.get_account_transactions(account_id, days=30, limit=10)
            print(f"✅ Successfully retrieved {len(transactions)} transactions")
            for txn in transactions[:3]:  # Show first 3
                print(f"   - {txn['date']}: {txn['name']} - ${txn['amount']}")
            print()

            print("5. Testing get_all_transactions...")
            all_txns = client.get_all_transactions(days=30, limit=20)
            print(f"✅ Successfully retrieved {len(all_txns)} transactions across all accounts")
            print()

        print("🎉 All tests passed! Your Plaid integration is working correctly.")

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print()
        print("Common issues:")
        print("- Make sure your PLAID_ACCESS_TOKEN is valid")
        print("- Check that you're using the sandbox environment")
        print("- Verify your Client ID and Secret are correct")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_plaid()
