import uuid
from langchain.tools import Tool


def create_ticket(issue_summary: str) -> str:
    """
    Buat tiket support ketika masalah tidak bisa diselesaikan otomatis
    atau user meminta eskalasi ke manusia.

    Ganti implementasi ini dengan panggilan API ke sistem tiket
    sungguhan (Zendesk, Freshdesk, Intercom, dll).
    """
    ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
    # TODO: kirim issue_summary ke sistem ticketing sungguhan di sini
    print(f"[TICKET CREATED] {ticket_id}: {issue_summary}")
    return (
        f"Tiket {ticket_id} berhasil dibuat untuk masalah: '{issue_summary}'. "
        "Tim support akan menghubungi dalam 1x24 jam kerja."
    )


ticketing_tool = Tool(
    name="create_support_ticket",
    func=create_ticket,
    description=(
        "Gunakan ketika masalah user tidak bisa diselesaikan lewat tool lain, "
        "user secara eksplisit minta bicara dengan manusia, atau user terdengar "
        "frustrasi/marah. Input: ringkasan singkat masalah user."
    ),
)
