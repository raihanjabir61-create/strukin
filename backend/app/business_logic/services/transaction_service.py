"""Service pengelolaan transaksi dengan perhitungan deterministik (Materi 4 & 5)."""

from decimal import Decimal
from app.business_logic.exceptions import (
    AuthorizationError,
    CategoryNotFoundError,
    TransactionNotFoundError,
    TransactionValidationError,
)
from app.business_logic.interfaces.repositories import (
    ICategoryRepository,
    ITransactionRepository,
)
from app.models.entities import Transaction, TransactionItem
from app.schemas.transaction import TransactionCreate, TransactionItemInput, TransactionUpdate


class TransactionService:
    def __init__(
        self,
        transaction_repo: ITransactionRepository,
        category_repo: ICategoryRepository,
    ) -> None:
        self._transactions = transaction_repo
        self._categories = category_repo

    @staticmethod
    def build_items_and_subtotal(
        items_input: list[TransactionItemInput],
    ) -> tuple[list[TransactionItem], Decimal]:
        if not items_input:
            raise TransactionValidationError("Transaksi harus memiliki minimal satu item.")

        built_items: list[TransactionItem] = []
        items_subtotal = Decimal("0.00")

        for item in items_input:
            if item.quantity <= 0:
                raise TransactionValidationError("Kuantitas barang harus lebih dari 0.")
            if item.unit_price < 0:
                raise TransactionValidationError("Harga satuan tidak boleh negatif.")
            subtotal = (item.quantity * item.unit_price).quantize(Decimal("0.01"))
            items_subtotal += subtotal
            built_items.append(
                TransactionItem(
                    item_name=item.item_name.strip(),
                    quantity=item.quantity,
                    unit_price=item.unit_price.quantize(Decimal("0.01")),
                    subtotal=subtotal,
                )
            )

        return built_items, items_subtotal.quantize(Decimal("0.01"))

    @staticmethod
    def calculate_grand_total(
        *,
        items_subtotal: Decimal,
        discount_amount: Decimal = Decimal("0.00"),
        tax_amount: Decimal = Decimal("0.00"),
        service_charge: Decimal = Decimal("0.00"),
        other_charges: Decimal = Decimal("0.00"),
        rounding_amount: Decimal = Decimal("0.00"),
        tax_included: bool = False,
    ) -> Decimal:
        """Menghitung total akhir transaksi secara deterministik tanpa penghitungan ganda."""
        if discount_amount < 0 or tax_amount < 0 or service_charge < 0 or other_charges < 0:
            raise TransactionValidationError("Komponen diskon, pajak, service, dan biaya lain tidak boleh negatif.")

        if tax_included:
            grand_total = items_subtotal - discount_amount + other_charges + rounding_amount
        else:
            grand_total = (
                items_subtotal
                - discount_amount
                + tax_amount
                + service_charge
                + other_charges
                + rounding_amount
            )

        grand_total = grand_total.quantize(Decimal("0.01"))
        if grand_total < 0:
            raise TransactionValidationError("Total akhir transaksi tidak boleh negatif.")
        return grand_total

    def _validate_category_access(self, user_id: int, category_id: int) -> None:
        category = self._categories.get_by_id(category_id)
        if not category:
            raise CategoryNotFoundError()
        if category.user_id is not None and category.user_id != user_id:
            raise AuthorizationError("Anda tidak memiliki akses ke kategori ini.")

    def create_transaction(
        self,
        user_id: int,
        payload: TransactionCreate,
        receipt_id: int | None = None,
    ) -> Transaction:
        self._validate_category_access(user_id, payload.category_id)
        items, items_subtotal = self.build_items_and_subtotal(payload.items)

        discount = payload.discount_amount.quantize(Decimal("0.01"))
        tax = payload.tax_amount.quantize(Decimal("0.01"))
        service = payload.service_charge.quantize(Decimal("0.01"))
        other = payload.other_charges.quantize(Decimal("0.01"))
        rounding = payload.rounding_amount.quantize(Decimal("0.01"))

        grand_total = self.calculate_grand_total(
            items_subtotal=items_subtotal,
            discount_amount=discount,
            tax_amount=tax,
            service_charge=service,
            other_charges=other,
            rounding_amount=rounding,
            tax_included=payload.tax_included,
        )

        tx = Transaction(
            user_id=user_id,
            receipt_id=receipt_id,
            category_id=payload.category_id,
            transaction_date=payload.transaction_date,
            store_name=payload.store_name.strip(),
            items_subtotal=items_subtotal,
            discount_amount=discount,
            tax_amount=tax,
            service_charge=service,
            other_charges=other,
            rounding_amount=rounding,
            total_amount=grand_total,
            notes=payload.notes,
            items=items,
        )
        created = self._transactions.create(tx)
        return self._transactions.get_by_id(created.id) or created

    def list_transactions(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        category_id: int | None = None,
    ) -> list[Transaction]:
        return self._transactions.list_by_user(
            user_id=user_id, month=month, year=year, category_id=category_id
        )

    def get_transaction(self, user_id: int, transaction_id: int) -> Transaction:
        tx = self._transactions.get_by_id(transaction_id)
        if not tx:
            raise TransactionNotFoundError()
        if tx.user_id != user_id:
            raise AuthorizationError("Anda tidak memiliki akses ke transaksi ini.")
        return tx

    def update_transaction(
        self, user_id: int, transaction_id: int, payload: TransactionUpdate
    ) -> Transaction:
        tx = self.get_transaction(user_id, transaction_id)
        if payload.category_id is not None:
            self._validate_category_access(user_id, payload.category_id)
            tx.category_id = payload.category_id
        if payload.transaction_date is not None:
            tx.transaction_date = payload.transaction_date
        if payload.store_name is not None:
            tx.store_name = payload.store_name.strip()
        if payload.notes is not None:
            tx.notes = payload.notes

        recalculate = False
        if payload.items is not None:
            new_items, items_subtotal = self.build_items_and_subtotal(payload.items)
            tx.items.clear()
            tx.items.extend(new_items)
            tx.items_subtotal = items_subtotal
            recalculate = True

        if payload.discount_amount is not None:
            tx.discount_amount = payload.discount_amount.quantize(Decimal("0.01"))
            recalculate = True
        if payload.tax_amount is not None:
            tx.tax_amount = payload.tax_amount.quantize(Decimal("0.01"))
            recalculate = True
        if payload.service_charge is not None:
            tx.service_charge = payload.service_charge.quantize(Decimal("0.01"))
            recalculate = True
        if payload.other_charges is not None:
            tx.other_charges = payload.other_charges.quantize(Decimal("0.01"))
            recalculate = True
        if payload.rounding_amount is not None:
            tx.rounding_amount = payload.rounding_amount.quantize(Decimal("0.01"))
            recalculate = True

        if recalculate:
            tx.total_amount = self.calculate_grand_total(
                items_subtotal=tx.items_subtotal,
                discount_amount=tx.discount_amount,
                tax_amount=tx.tax_amount,
                service_charge=tx.service_charge,
                other_charges=tx.other_charges,
                rounding_amount=tx.rounding_amount,
                tax_included=payload.tax_included,
            )

        return self._transactions.update(tx)

    def delete_transaction(self, user_id: int, transaction_id: int) -> None:
        tx = self.get_transaction(user_id, transaction_id)
        self._transactions.delete(tx)
