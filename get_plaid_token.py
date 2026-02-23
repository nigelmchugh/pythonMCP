#!/usr/bin/env python3
"""
Helper script to generate a Plaid sandbox access token.
This creates a sandbox Item and returns an access token for testing.
"""
import os
from dotenv import load_dotenv
from plaid.api import plaid_api
from plaid.model.sandbox_public_token_create_request import SandboxPublicTokenCreateRequest
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
from plaid.model.products import Products
from plaid.configuration import Configuration
from plaid.api_client import ApiClient
import plaid


def create_sandbox_token():
    """Create a sandbox access token for testing"""
    load_dotenv()

    client_id = os.getenv("PLAID_CLIENT_ID")
    secret = os.getenv("PLAID_SECRET")

    if not client_id or not secret:
        print("❌ Error: PLAID_CLIENT_ID and PLAID_SECRET must be set in .env file")
        return

    print("Creating Plaid Sandbox Access Token...")
    print("-" * 50)

    # Configure Plaid client
    configuration = Configuration(
        host=plaid.Environment.Sandbox,
        api_key={
            'clientId': client_id,
            'secret': secret,
        }
    )

    api_client = ApiClient(configuration)
    client = plaid_api.PlaidApi(api_client)

    try:
        # Create a sandbox public token
        print("Step 1: Creating sandbox public token...")
        request = SandboxPublicTokenCreateRequest(
            institution_id='ins_109508',  # Chase
            initial_products=[Products('transactions'), Products('auth')]
        )
        response = client.sandbox_public_token_create(request)
        public_token = response['public_token']
        print(f"✅ Public token created: {public_token[:20]}...")

        # Exchange public token for access token
        print("\nStep 2: Exchanging for access token...")
        exchange_request = ItemPublicTokenExchangeRequest(
            public_token=public_token
        )
        exchange_response = client.item_public_token_exchange(exchange_request)
        access_token = exchange_response['access_token']

        print(f"\n✅ Success! Your access token is:")
        print(f"\n{access_token}\n")
        print("Add this to your .env file as:")
        print(f"PLAID_ACCESS_TOKEN={access_token}")
        print("\nThis is a sandbox token with test data from Chase bank.")

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    create_sandbox_token()
