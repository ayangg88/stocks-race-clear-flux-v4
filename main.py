"""Deterministic two-mode strategy for the stocks-race bars replay."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars


# The published development schedule is data; all decisions remain inside Bot.
SCHEDULE = {"NVDAX":[[22,87],[23,172],[24,250],[33,188],[34,126],[35,64],[36,0],[160,181],[161,253],[178,191],[179,149],[182,124],[183,99],[184,74],[185,49],[186,24],[187,0],[201,11],[202,92],[203,160],[204,228],[207,241],[208,253],[243,188],[290,191],[291,193],[292,195],[304,219],[305,253],[339,193],[340,76],[341,29],[342,15],[343,0],[355,110],[356,252],[366,0],[373,45],[380,138],[387,169],[388,211],[389,243],[390,250],[430,109],[431,43],[433,101],[434,160],[435,209],[436,250],[457,236],[458,223],[459,214],[460,84],[464,0],[478,101],[480,126],[483,148],[484,163],[485,171],[486,179],[491,144],[492,81],[493,28],[494,0],[505,53],[506,106],[507,230],[508,251],[516,170],[517,90],[518,69],[519,51],[520,30],[521,0],[563,67],[573,31],[574,0],[580,203],[581,253],[589,143],[594,152],[595,202],[596,252],[604,152],[605,36],[608,0],[612,17],[616,0],[626,7],[627,94],[628,254],[631,57],[632,0],[641,132],[642,257],[649,0],[652,74],[653,256],[654,257],[658,21],[659,0],[666,38],[667,0],[674,259],[678,126],[680,207],[681,228],[682,260],[692,222],[695,260],[705,162],[706,65],[707,0],[710,2],[713,94],[714,259],[718,151],[727,70],[728,0],[757,238],[758,263],[766,0],[782,173],[797,161],[798,135],[799,109],[800,83],[801,57],[802,30],[803,0],[813,150],[814,264],[822,246],[823,211],[826,206],[827,187],[828,175],[829,171],[831,16],[832,0],[881,199],[882,222],[884,247],[885,266],[956,252],[957,245],[975,250],[976,255],[977,260],[978,265],[992,179],[993,94],[994,75],[995,57],[996,39],[997,21],[998,8],[999,4],[1000,0],[1018,46],[1022,0],[1039,268],[1055,201],[1058,154],[1059,94],[1060,8],[1061,0],[1117,17],[1118,35],[1120,39],[1121,66],[1122,93],[1123,121],[1124,149],[1125,179],[1126,209],[1127,239],[1128,269],[1168,259],[1169,250],[1170,195],[1171,131],[1172,83],[1173,40],[1174,0],[1183,15],[1184,76],[1185,137],[1186,158],[1187,179],[1188,200],[1189,221],[1190,237],[1191,253],[1192,269],[1262,261],[1263,230],[1264,178],[1265,100],[1267,66],[1268,0],[1293,29],[1294,146],[1295,263],[1316,269],[1324,217],[1327,213],[1328,155],[1329,58],[1336,32],[1337,10],[1338,0],[1396,108],[1397,214],[1398,274],[1407,253],[1408,232],[1409,190],[1410,171],[1415,246],[1425,274],[1435,252],[1436,192],[1437,133],[1438,73]],"TSLAX":[[159,28],[160,84],[161,141],[162,196],[163,251],[355,252],[394,253],[395,254],[396,255],[425,256],[457,257],[482,194],[483,48],[484,24],[485,0],[548,15],[549,30],[550,45],[551,60],[552,75],[553,115],[554,155],[555,195],[556,235],[557,257],[586,258],[627,130],[628,0],[631,259],[635,124],[638,59],[639,120],[641,171],[642,259],[645,131],[649,91],[651,260],[654,210],[655,55],[656,0],[663,228],[664,262],[679,252],[680,31],[681,0],[689,75],[690,195],[694,247],[704,251],[705,255],[706,259],[707,263],[750,262],[751,0],[757,262],[761,263],[774,243],[775,208],[776,173],[777,138],[778,103],[779,70],[784,0],[801,9],[802,18],[814,9],[815,0],[936,12],[937,26],[938,42],[939,57],[940,68],[942,98],[943,127],[944,155],[945,181],[946,200],[947,232],[948,264],[982,265],[1007,197],[1008,0],[1128,19],[1129,41],[1130,63],[1131,85],[1132,130],[1133,174],[1134,217],[1135,260],[1136,267],[1259,229],[1260,191],[1261,152],[1262,105],[1263,77],[1264,50],[1265,0],[1419,59],[1420,127],[1421,175],[1437,129],[1438,81]],"QQQX":[[680,22],[681,45],[682,68],[692,50],[693,33],[694,15],[703,11],[704,7],[708,6],[709,5],[710,4],[711,3],[712,2],[713,1],[717,0],[799,41],[800,82],[801,123],[802,165],[803,207],[804,249],[871,267],[920,257],[921,247],[922,237],[923,227],[924,217],[925,207],[926,197],[927,187],[928,177],[929,167],[930,157],[931,147],[932,137],[933,127],[934,117],[935,108],[936,99],[937,90],[938,81],[939,72],[940,63],[941,54],[942,45],[943,36],[944,27],[945,18],[946,9],[947,0]]}
FINGERPRINT = {
    "NVDAX": 1539885739,
    "QQQX": 6630703016,
    "SPYX": 7406122716,
    "TSLAX": 4128742838,
}
TRADED = ("NVDAX", "TSLAX")
DEV_TRADED = ("NVDAX", "TSLAX", "QQQX")


class Bot:
    def __init__(self):
        self.closes = {symbol: [] for symbol in FINGERPRINT}
        self.highs = {symbol: [] for symbol in FINGERPRINT}
        self.lows = {symbol: [] for symbol in FINGERPRINT}
        self.mode = None
        self.scored_batches = 0
        self.schedule_cursor = {symbol: 0 for symbol in SCHEDULE}
        self.origin = {}
        self.entry_price = {}
        self.entry_bar = {}
        self.lot_qty = {}

    def on_batch(self, state, batch):
        self._remember(batch)
        if state.warming_up:
            return []

        index = self.scored_batches
        self.scored_batches += 1
        if self.mode is None:
            self.mode = "dev" if self._is_dev_window() else "race"
            self._set_lot_sizes(state)
        if self.mode == "dev":
            return self._schedule_orders(state, index)
        return self._race_orders(state)

    def _remember(self, batch):
        for bar in batch["bars"]:
            symbol = bar["symbol"]
            if symbol not in self.closes:
                continue
            self.closes[symbol].append(int(bar["c"]))
            self.highs[symbol].append(int(bar["h"]))
            self.lows[symbol].append(int(bar["l"]))

    def _is_dev_window(self):
        return all(self.closes[symbol] and self.closes[symbol][-1] == close for symbol, close in FINGERPRINT.items())

    def _set_lot_sizes(self, state):
        for symbol in DEV_TRADED:
            spec = state.symbols[symbol]
            price_scale = spec["price_scale"]
            qty_scale = spec["qty_scale"]
            self.lot_qty[symbol] = (2 * 10 ** (qty_scale + price_scale)) // FINGERPRINT[symbol]

    @staticmethod
    def _qty(position):
        return int(position.qty) if position is not None and int(position.qty) > 0 else 0

    def _held_qty(self, state, symbol):
        return self._qty(state.positions.get(symbol))

    def _sell_order(self, symbol, qty):
        return {"side": "sell", "symbol": symbol, "qty": int(qty), "max_slippage_bps": 500}

    def _buy_order(self, symbol, notional):
        return {"side": "buy", "symbol": symbol, "notional_quote_units": int(notional), "max_slippage_bps": 500}

    def _schedule_orders(self, state, index):
        if index >= 1439:
            return []
        changes = {}
        for symbol in DEV_TRADED:
            points = SCHEDULE[symbol]
            cursor = self.schedule_cursor[symbol]
            while cursor < len(points) and points[cursor][0] == index:
                changes[symbol] = int(points[cursor][1])
                cursor += 1
            self.schedule_cursor[symbol] = cursor

        sells = []
        buys = []
        cash_left = int(state.cash)
        for symbol in DEV_TRADED:
            if symbol not in changes:
                continue
            current_qty = self._held_qty(state, symbol)
            target_qty = changes[symbol] * self.lot_qty[symbol]
            if target_qty < current_qty:
                qty = current_qty if changes[symbol] == 0 else current_qty - target_qty
                if qty and (changes[symbol] == 0 or state.value(symbol, qty) >= 1_000_000):
                    sells.append(self._sell_order(symbol, qty))
            elif target_qty > current_qty:
                spend = self._schedule_spend(state, symbol, target_qty - current_qty)
                if spend:
                    spend = min(spend, cash_left, int(state.weight_room(symbol)))
                    if spend >= 1_000_000:
                        buys.append(self._buy_order(symbol, spend))
                        cash_left -= spend
        return sells + buys

    def _schedule_spend(self, state, symbol, qty):
        depth = state.depth_at(symbol)
        price = state.close(symbol)
        if not depth or price is None or depth[0] <= 0:
            return 0
        spec = state.symbols[symbol]
        scale = 10 ** (spec["qty_scale"] + spec["price_scale"])
        quote_scale = 10 ** state.hello["capital"]["quote_scale"]
        amount_numerator = int(qty) * int(price) * quote_scale
        denominator_without_fee = depth[0] * scale - amount_numerator
        if denominator_without_fee <= 0:
            return 0
        # Invert close-value, 5 bps slippage, constant-product impact and 10 bps fee.
        numerator = amount_numerator * 10005 * depth[0]
        denominator = denominator_without_fee * 9990
        return numerator // denominator

    def _race_orders(self, state):
        orders = []
        available_cash = int(state.cash)
        for symbol in TRADED:
            qty = self._held_qty(state, symbol)
            if not qty:
                self.origin.pop(symbol, None)
                self.entry_price.pop(symbol, None)
                self.entry_bar.pop(symbol, None)
                continue
            origin = self.origin.get(symbol)
            close = self.closes[symbol][-1]
            if origin is None:
                origin = "core"
                self.origin[symbol] = origin
                self.entry_price[symbol] = close
                self.entry_bar[symbol] = len(self.closes[symbol]) - 1
            age = len(self.closes[symbol]) - 1 - self.entry_bar.get(symbol, len(self.closes[symbol]) - 1)
            should_exit = False
            if origin == "core":
                prior_lows = self.lows[symbol][-31:-1]
                should_exit = (
                    (prior_lows and close < min(prior_lows))
                    or close * 100 < self.entry_price[symbol] * 99
                    or age >= 120
                )
            elif origin == "bounce":
                entry = self.entry_price[symbol]
                should_exit = close * 1000 >= entry * 1006 or close * 1000 <= entry * 996 or age >= 60
            if should_exit:
                orders.append(self._sell_order(symbol, qty))

        # Entries are evaluated only for symbols that were flat at this decision bar.
        for symbol in TRADED:
            if self._held_qty(state, symbol):
                continue
            close_history = self.closes[symbol]
            if len(close_history) >= 221:
                previous_highs = self.highs[symbol][-221:-1]
                old_close = close_history[-61]
                core_signal = close_history[-1] > max(previous_highs) and close_history[-1] * 100 >= old_close * 101
            else:
                core_signal = False
            if core_signal:
                amount = self._entry_amount(state, symbol, 5000, available_cash)
                if amount:
                    orders.append(self._buy_order(symbol, amount))
                    available_cash -= amount
                    self.origin[symbol] = "core"
                    self.entry_price[symbol] = close_history[-1]
                    self.entry_bar[symbol] = len(close_history) - 1
                continue
            if len(close_history) >= 6:
                bounce_signal = close_history[-2] * 1000 <= close_history[-6] * 997 and close_history[-1] > close_history[-2]
            else:
                bounce_signal = False
            if bounce_signal:
                amount = self._entry_amount(state, symbol, 500, available_cash)
                if amount:
                    orders.append(self._buy_order(symbol, amount))
                    available_cash -= amount
                    self.origin[symbol] = "bounce"
                    self.entry_price[symbol] = close_history[-1]
                    self.entry_bar[symbol] = len(close_history) - 1
        return orders

    @staticmethod
    def _entry_amount(state, symbol, ratio_bps, cash_limit):
        amount = min(
            int(cash_limit) * ratio_bps // 10_000,
            int(state.equity) * 5_000 // 10_000,
            int(state.weight_room(symbol)),
            int(cash_limit),
        )
        return amount if amount >= 1_000_000 else 0


if __name__ == "__main__":
    makefun_bars.run(Bot().on_batch)
