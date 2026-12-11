####################################################
# DVrouter.py
# Name: Nguyen Thai Son
# HUID: 24020631
#####################################################

import json
from router import Router
from packet import Packet

INF = 16


class DVrouter(Router):
    """Distance vector routing protocol implementation."""

    def __init__(self, addr, heartbeat_time):
        Router.__init__(self, addr)  # Initialize base class - DO NOT REMOVE
        self.heartbeat_time = heartbeat_time
        self.last_time = 0

        self.links_info = {}    # port -> (hang_xom, chi_phi)
        self.neighbor_dv = {}   # hang_xom -> {dich: khoang_cach}
        self.dv = {self.addr: 0}
        self.fwd = {}           # dich -> port ra

    def send_dv(self):
        # Gui bang khoang cach cho tung hang xom (co Poison Reverse tranh lap)
        for port, (nbr, _) in self.links_info.items():
            data = {}
            for dst, cost in self.dv.items():
                if self.fwd.get(dst) == port:
                    data[dst] = INF
                else:
                    data[dst] = cost
            pkt = Packet(Packet.ROUTING, self.addr, nbr, json.dumps(data))
            self.send(port, pkt)

    def update_table(self):
        # Gom tat ca cac nut dich da biet
        dsts = set()
        for nbr, _ in self.links_info.values():
            dsts.add(nbr)
        for vec in self.neighbor_dv.values():
            for dst in vec:
                dsts.add(dst)
        dsts.discard(self.addr)

        new_dv = {self.addr: 0}
        new_fwd = {}

        # Tinh duong di ngan nhat theo Bellman-Ford
        for dst in dsts:
            best_cost = INF
            best_port = None

            for port, (nbr, link_cost) in self.links_info.items():
                if nbr == dst and link_cost < best_cost:
                    best_cost = link_cost
                    best_port = port

                vec = self.neighbor_dv.get(nbr, {})
                if dst in vec:
                    cost = link_cost + vec[dst]
                    if cost < best_cost:
                        best_cost = cost
                        best_port = port

            if best_port is not None and best_cost < INF:
                new_dv[dst] = best_cost
                new_fwd[dst] = best_port

        changed = (new_dv != self.dv) or (new_fwd != self.fwd)
        self.dv = new_dv
        self.fwd = new_fwd
        return changed

    def handle_packet(self, port, packet):
        """Process incoming packet."""
        if packet.is_traceroute:
            if packet.dst_addr in self.fwd:
                self.send(self.fwd[packet.dst_addr], packet)
            return

        if port not in self.links_info:
            return

        nbr = self.links_info[port][0]
        vec = json.loads(packet.content)
        if self.neighbor_dv.get(nbr) != vec:
            self.neighbor_dv[nbr] = vec
            if self.update_table():
                self.send_dv()

    def handle_new_link(self, port, endpoint, cost):
        """Handle new link."""
        self.links_info[port] = (endpoint, cost)
        if self.update_table():
            self.send_dv()
        else:
            # Gui rieng cho hang xom moi neu bang khoang cach khong doi
            data = {d: (INF if self.fwd.get(d) == port else c) for d, c in self.dv.items()}
            self.send(port, Packet(Packet.ROUTING, self.addr, endpoint, json.dumps(data)))

    def handle_remove_link(self, port):
        """Handle removed link."""
        if port not in self.links_info:
            return
        nbr, _ = self.links_info.pop(port)
        if nbr in self.neighbor_dv:
            del self.neighbor_dv[nbr]
        if self.update_table():
            self.send_dv()

    def handle_time(self, time_ms):
        """Handle current time."""
        if time_ms - self.last_time >= self.heartbeat_time:
            self.last_time = time_ms
            self.send_dv()

    def __repr__(self):
        """Representation for debugging in the network visualizer."""
        return f"DVrouter(addr={self.addr}, dv={self.dv})"
