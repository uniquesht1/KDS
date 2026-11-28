"""Minimal ESC/POS byte formatter for thermal kitchen/receipt printers."""

ESC_INIT = b"\x1b@"       # ESC @ : Initialize printer
ESC_BOLD_ON = b"\x1bE\x01"
ESC_BOLD_OFF = b"\x1bE\x00"
GS_CUT = b"\x1dV\x00"     # GS V 0 : Full cut


def build_escpos_receipt(order) -> bytes:
    """Format an Order instance into raw ESC/POS bytes."""
    lines = [
        ESC_INIT,
        ESC_BOLD_ON,
        f"KITCHEN TICKET #{order.pk}\n".encode("ascii", "replace"),
        ESC_BOLD_OFF,
        f"Branch: {order.branch}\n".encode("ascii", "replace"),
        b"-" * 32 + b"\n",
    ]
    for item in order.items:
        name = str(item.get("name", "Item"))[:20]
        qty = int(item.get("qty", 1))
        price = item.get("price", 0)
        lines.append(f"{qty}x {name:<20} {price}\n".encode("ascii", "replace"))
    lines.extend(
        [
            b"-" * 32 + b"\n",
            ESC_BOLD_ON,
            f"TOTAL NPR: {order.total_npr}\n\n\n".encode("ascii", "replace"),
            ESC_BOLD_OFF,
            GS_CUT,
        ]
    )
    return b"".join(lines)
