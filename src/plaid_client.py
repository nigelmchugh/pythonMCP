"""Plaid API Client for banking data"""
import os
from typing import Optional, Dict, Any, List
from plaid.model.accounts_get_request import AccountsGetRequest
from plaid.model.transactions_get_request import TransactionsGetRequest
from plaid.model.transactions_get_request_options import TransactionsGetRequestOptions
from plaid.api import plaid_api
from plaid.configuration import Configuration
from plaid.api_client import ApiClient
import plaid
from datetime import datetime, timedelta


class PlaidClient:
    """Client for Plaid banking APIs"""

    def __init__(
        self,
        client_id: Optional[str] = None,
        secret: Optional[str] = None,
        environment: Optional[str] = None,
        access_token: Optional[str] = None
    ):
        self.client_id = client_id or os.getenv("PLAID_CLIENT_ID")
        self.secret = secret or os.getenv("PLAID_SECRET")
        self.access_token = access_token or os.getenv("PLAID_ACCESS_TOKEN")

        # Set environment (sandbox, development, production)
        env = environment or os.getenv("PLAID_ENV", "sandbox")
        if env == "sandbox":
            host = plaid.Environment.Sandbox
        elif env == "development":
            host = plaid.Environment.Development
        else:
            host = plaid.Environment.Production

        # Configure Plaid client
        configuration = Configuration(
            host=host,
            api_key={
                'clientId': self.client_id,
                'secret': self.secret,
            }
        )

        api_client = ApiClient(configuration)
        self.client = plaid_api.PlaidApi(api_client)

    def get_accounts(self) -> List[Dict[str, Any]]:
        """Get list of accounts"""
        request = AccountsGetRequest(access_token=self.access_token)
        response = self.client.accounts_get(request)

        accounts = []
        for account in response['accounts']:
            accounts.append({
                'account_id': account['account_id'],
                'name': account['name'],
                'official_name': account.get('official_name'),
                'type': str(account['type']),
                'subtype': str(account['subtype']),
                'mask': account.get('mask'),
                'balances': {
                    'current': account['balances']['current'],
                    'available': account['balances'].get('available'),
                    'limit': account['balances'].get('limit'),
                    'iso_currency_code': account['balances'].get('iso_currency_code', 'USD')
                }
            })

        return accounts

    def get_account_details(self, account_id: str) -> Dict[str, Any]:
        """Get details for a specific account"""
        request = AccountsGetRequest(access_token=self.access_token)
        response = self.client.accounts_get(request)

        for account in response['accounts']:
            if account['account_id'] == account_id:
                return {
                    'account_id': account['account_id'],
                    'name': account['name'],
                    'official_name': account.get('official_name'),
                    'type': str(account['type']),
                    'subtype': str(account['subtype']),
                    'mask': account.get('mask'),
                    'balances': {
                        'current': account['balances']['current'],
                        'available': account['balances'].get('available'),
                        'limit': account['balances'].get('limit'),
                        'iso_currency_code': account['balances'].get('iso_currency_code', 'USD')
                    }
                }

        raise ValueError(f"Account {account_id} not found")

    def get_account_balance(self, account_id: str) -> Dict[str, Any]:
        """Get balance for a specific account"""
        account = self.get_account_details(account_id)
        return account['balances']

    def get_account_transactions(
        self,
        account_id: str,
        days: int = 30,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get transactions for a specific account"""
        start_date = (datetime.now() - timedelta(days=days)).date()
        end_date = datetime.now().date()

        request = TransactionsGetRequest(
            access_token=self.access_token,
            start_date=start_date,
            end_date=end_date,
            options=TransactionsGetRequestOptions(
                account_ids=[account_id],
                count=limit
            )
        )

        response = self.client.transactions_get(request)

        transactions = []
        for txn in response['transactions']:
            if txn['account_id'] == account_id:
                transactions.append({
                    'transaction_id': txn['transaction_id'],
                    'account_id': txn['account_id'],
                    'amount': txn['amount'],
                    'date': str(txn['date']),
                    'name': txn['name'],
                    'merchant_name': txn.get('merchant_name'),
                    'category': txn.get('category', []),
                    'pending': txn['pending'],
                    'iso_currency_code': txn.get('iso_currency_code', 'USD')
                })

        return transactions

    def get_all_transactions(
        self,
        days: int = 30,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get all transactions across all accounts"""
        start_date = (datetime.now() - timedelta(days=days)).date()
        end_date = datetime.now().date()

        request = TransactionsGetRequest(
            access_token=self.access_token,
            start_date=start_date,
            end_date=end_date,
            options=TransactionsGetRequestOptions(count=limit)
        )

        response = self.client.transactions_get(request)

        transactions = []
        for txn in response['transactions']:
            transactions.append({
                'transaction_id': txn['transaction_id'],
                'account_id': txn['account_id'],
                'amount': txn['amount'],
                'date': str(txn['date']),
                'name': txn['name'],
                'merchant_name': txn.get('merchant_name'),
                'category': txn.get('category', []),
                'pending': txn['pending'],
                'iso_currency_code': txn.get('iso_currency_code', 'USD')
            })

        return transactions
