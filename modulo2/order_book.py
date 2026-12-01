from dataclasses import dataclass
from collections import deque


@dataclass
class Order:
    id: int
    trader: str
    side: str                       # "buy" o "sell"
    qty: int                        # lo que FALTA por ejecutar (visible + oculto)
    price: int | None               # en centavos; None = market order
    display_qty: int | None = None  # None = orden normal; un número = iceberg
    visible: int = 0                # lo que se muestra AHORA en el libro
    canceled: bool = False

    def refill(self):
        # Orden normal: muestra todo. Iceberg: muestra hasta display_qty.
        if self.display_qty is None:
            self.visible = self.qty
        else:
            self.visible = min(self.display_qty, self.qty)


class OrderBook:
    def __init__(self):
        # bids y asks: precio -> deque de órdenes
        # orders: id -> Order (solo las que siguen vivas en el libro)
        # next_id: contador que empieza en 1
        self.bids = {}
        self.asks = {}
        self.orders = {}
        self.next_id = 1

    def _book_side(self, side):
        # Regresa el diccionario donde DESCANSA una orden de ese lado.
        if side == "buy":
            return self.bids
        elif side == "sell":
            return self.asks
        else:
            raise ValueError(f"side inválido: {side}")

    def _new_order(self, trader, side, qty, price, display_qty=None):
        order = Order(self.next_id, trader, side, qty, price, display_qty)
        order.refill()
        self.next_id += 1
        return order

    def _match(self, order):
        # 1. El lado contrario: si compro, me como asks; si vendo, bids.
        if order.side == "buy":
            opposite = self.asks
        else:
            opposite = self.bids

        trades = []

        # 2. Sigo mientras me falte cantidad y haya órdenes del otro lado.
        while order.qty > 0 and opposite:

            # 3. Mejor precio del otro lado: el ask más bajo o el bid más alto.
            if order.side == "buy":
                best = min(opposite)
            else:
                best = max(opposite)

            # 4. ¿Cruza? Una market order (price None) siempre cruza.
            #    Si el mejor no cruza, ninguno de los demás lo hará.
            if order.price is not None:
                if order.side == "buy" and best > order.price:
                    break
                if order.side == "sell" and best < order.price:
                    break

            # 5. Prioridad de tiempo: la primera de la fila en ese precio.
            queue = opposite[best]
            resting = queue[0]

            # 5b. Lazy deletion: si estaba cancelada, la tiro y sigo.
            if resting.canceled:
                queue.popleft()
                if not queue:
                    del opposite[best]
                continue

            # 6. Se ejecuta lo menor entre lo que quiero y lo que ella MUESTRA.
            fill = min(order.qty, resting.visible)

            # 7. Registro (comprador, vendedor, cantidad, precio).
            #    El precio es el de la orden que ya estaba: best.
            if order.side == "buy":
                trades.append((order.trader, resting.trader, fill, best))
            else:
                trades.append((resting.trader, order.trader, fill, best))

            # 8. Las dos órdenes pierden lo mismo.
            order.qty -= fill
            resting.qty -= fill
            resting.visible -= fill

            # 9. Si se le acabó lo visible, sale del frente de la fila.
            if resting.visible == 0:
                queue.popleft()
                if resting.qty > 0:
                    # Iceberg con oculto: se recarga y va AL FINAL de la fila.
                    resting.refill()
                    queue.append(resting)
                else:
                    # Agotada: ya no vive en el libro.
                    del self.orders[resting.id]

            # 10. Si la fila quedó vacía, se borra ese precio.
            if not queue:
                del opposite[best]

        return trades

    def add_limit(self, trader, side, qty, price, display_qty=None):
        # 1. Validar side y obtener mi lado del libro
        book_side = self._book_side(side)

        # 2. Crear la orden (con id y lo visible)
        order = self._new_order(trader, side, qty, price, display_qty)

        # 3. Intentar cruzar
        trades = self._match(order)

        # 4. Solo si sobra cantidad, se forma y se registra
        if order.qty > 0:
            order.refill()  # lo visible se calcula sobre lo que SOBRÓ
            book_side.setdefault(price, deque()).append(order)
            self.orders[order.id] = order

        # 5. Regresar lo que se ejecutó
        return trades

    def add_market(self, trader, side, qty):
        # Valida side (truena si es inválido). No usamos el resultado:
        # una market order nunca se forma en el libro.
        self._book_side(side)

        order = self._new_order(trader, side, qty, price=None)
        trades = self._match(order)

        # Lo que no se llenó se pierde (no se queda en el libro).
        return trades

    def cancel(self, order_id):
        # Lazy deletion: solo la marca. _match la tira cuando llegue a ella.
        order = self.orders.pop(order_id, None)
        if order is None:
            return False   # no existe o ya se ejecutó completa
        order.canceled = True
        return True

    def _print_side(self, titulo, book_side):
        print(f"--- {titulo} ---")
        for price in sorted(book_side, reverse=True):
            lista = []
            for order in book_side[price]:
                if order.canceled:
                    continue
                texto = f"{order.trader} {order.visible}"
                oculto = order.qty - order.visible
                if oculto > 0:
                    texto += f" (+{oculto} oculto)"
                lista.append(texto)
            if lista:  # no imprimir niveles con puras canceladas
                print(f"{price / 100:.2f}", "|", ", ".join(lista))

    def show(self):
        self._print_side("ASKS", self.asks)
        self._print_side("BIDS", self.bids)


def precio_promedio(trades):
    # Precio promedio ponderado por cantidad (VWAP), en centavos.
    total_qty = sum(q for _, _, q, _ in trades)
    total_dinero = sum(q * p for _, _, q, p in trades)
    return total_dinero / total_qty


# Esto solo corre si ejecutas este archivo directamente,
# no si lo importas desde otro archivo.
if __name__ == "__main__":
    book = OrderBook()

    # --- Libro inicial (ids 1 a 6) ---
    book.add_limit("diego", "buy", 500, 5000)
    book.add_limit("ana", "sell", 400, 5006)
    book.add_limit("beto", "sell", 200, 5004)
    book.add_limit("carla", "sell", 300, 5004)
    book.add_limit("eva", "buy", 200, 5000)
    book.add_limit("fito", "buy", 300, 4998)
    print("Libro inicial")
    book.show()

    def revisar(descripcion, trades, esperado):
        # Imprime las operaciones del paso y truena si no son las esperadas.
        print(f"\nPaso {descripcion}")
        print("  operaciones:", trades)
        assert trades == esperado, f"Paso {descripcion}: esperaba {esperado}"

    # --- Pasos 7 a 15 ---
    revisar("7 Gabi limit venta 300 @ 50.02",
            book.add_limit("gabi", "sell", 300, 5002),
            [])

    revisar("8 Hugo market compra 400",
            book.add_market("hugo", "buy", 400),
            [("hugo", "gabi", 300, 5002), ("hugo", "beto", 100, 5004)])

    print("\nPaso 9 Carla cancela (id 4)")
    assert book.cancel(4)

    revisar("10 Ivan market venta 600",
            book.add_market("ivan", "sell", 600),
            [("diego", "ivan", 500, 5000), ("eva", "ivan", 100, 5000)])

    revisar("11 Juli limit compra 300 @ 50.05",
            book.add_limit("juli", "buy", 300, 5005),
            [("juli", "beto", 100, 5004)])

    revisar("12 Kari iceberg venta 600 @ 50.06, muestra 200",
            book.add_limit("kari", "sell", 600, 5006, display_qty=200),
            [])

    revisar("13 Nico limit venta 100 @ 50.06",
            book.add_limit("nico", "sell", 100, 5006),
            [])

    revisar("14 Leo limit venta 400 @ 49.99",
            book.add_limit("leo", "sell", 400, 4999),
            [("juli", "leo", 200, 5005), ("eva", "leo", 100, 5000)])

    mejor_ask_antes = min(book.asks)   # para el bonus
    memo = book.add_market("memo", "buy", 900)
    revisar("15 Memo market compra 900",
            memo,
            [("memo", "leo", 100, 4999), ("memo", "ana", 400, 5006),
             ("memo", "kari", 200, 5006), ("memo", "nico", 100, 5006),
             ("memo", "kari", 100, 5006)])

    print("\nLibro final")
    book.show()

    # --- Libro final esperado ---
    vivos_asks = [(o.trader, o.qty, o.visible)
                  for p in book.asks for o in book.asks[p] if not o.canceled]
    vivos_bids = [(o.trader, o.qty, o.visible)
                  for p in book.bids for o in book.bids[p] if not o.canceled]
    assert list(book.asks) == [5006] and vivos_asks == [("kari", 300, 100)]
    assert list(book.bids) == [4998] and vivos_bids == [("fito", 300, 300)]

    # --- Bonus: cuánto le costó a Memo comerse el libro ---
    vwap = precio_promedio(memo)
    extra = sum(q * (p - mejor_ask_antes) for _, _, q, p in memo) / 100
    print(f"\nMemo: precio promedio {vwap / 100:.4f}, "
          f"mejor ask antes {mejor_ask_antes / 100:.2f}, "
          f"costo extra ${extra:.2f}")

    print("\nTodas las pruebas pasaron.")
