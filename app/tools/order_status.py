from langchain.tools import Tool
import httpx

from app.config import ORDER_API_BASE_URL


def get_order_status(order_id: str) -> str:
    """Cek status pesanan dari sistem order internal berdasarkan order ID."""
    order_id = order_id.strip()
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(f"{ORDER_API_BASE_URL}/orders/{order_id}")

        if resp.status_code == 200:
            data = resp.json()
            status = data.get("status", "tidak diketahui")
            eta = data.get("eta", "belum tersedia")
            return f"Status pesanan {order_id}: {status}. Estimasi tiba: {eta}."
        elif resp.status_code == 404:
            return f"Nomor pesanan {order_id} tidak ditemukan. Mohon periksa kembali nomornya."
        else:
            return f"Gagal mengambil status pesanan (kode {resp.status_code}). Coba lagi nanti."
    except httpx.RequestError:
        return (
            "Tidak bisa terhubung ke sistem order saat ini. "
            "Sarankan buat tiket support jika masalah berlanjut."
        )


order_status_tool = Tool(
    name="get_order_status",
    func=get_order_status,
    description=(
        "Gunakan untuk mengecek status dan estimasi pengiriman sebuah pesanan. "
        "Input: nomor order ID (string)."
    ),
)
