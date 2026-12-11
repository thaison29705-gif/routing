####################################################
# LSrouter.py
# Name: Nguyen Thai Son
# HUID: 24020631
#####################################################

import json
from router import Router
from packet import Packet


class LSrouter(Router):
    """Link state routing protocol implementation."""

    def __init__(self, addr, heartbeat_time):
        Router.__init__(self, addr)  # Initialize base class - DO NOT REMOVE
        self.heartbeat_time = heartbeat_time
        self.last_time = 0

        self.links_info = {}  # port -> (hang_xom, chi_phi)
        self.seq = 0
        self.lsdb = {self.addr: (0, {})}  # router -> (seq, {hang_xom: chi_phi})
        self.fwd = {}  # dich -> port ra

    def update_own_lsdb(self):
        # Cap nhat trang thai lien ket cua chinh router nay va tang seq
        own_links = {}
        for port, (nbr, cost) in self.links_info.items():
            if nbr not in own_links or cost < own_links[nbr]:
                own_links[nbr] = cost
        self.seq += 1
        self.lsdb[self.addr] = (self.seq, own_links)

    def send_lsp(self, origin, seq, links, skip_port=None):
        payload = json.dumps({"origin": origin, "seq": seq, "links": links})
        for port, (nbr, _) in self.links_info.items():
            if port != skip_port:
                self.send(port, Packet(Packet.ROUTING, self.addr, nbr, payload))

    def run_dijkstra(self):
        # Tim port noi truc tiep nho nhat toi tung hang xom
        direct_port = {}
        direct_cost = {}
        for port, (nbr, cost) in self.links_info.items():
            if nbr not in direct_cost or cost < direct_cost[nbr]:
                direct_cost[nbr] = cost
                direct_port[nbr] = port

        dist = {self.addr: 0}
        first_hop = {}
        visited = set()

        # Thuat toan Dijkstra tim duong di ngan nhat
        while True:
            u = None
            best = float("inf")
            for node, d in dist.items():
                if node not in visited and d < best:
                    best = d
                    u = node

            if u is None:
                break
            visited.add(u)

            if u not in self.lsdb:
                continue

            _, neighbors = self.lsdb[u]
            for v, w in neighbors.items():
                new_d = best + w
                if new_d < dist.get(v, float("inf")):
                    dist[v] = new_d
                    first_hop[v] = v if u == self.addr else first_hop[u]

        # Cap nhat bang chuyen tiep
        new_fwd = {}
        for dst, hop in first_hop.items():
            if dst != self.addr and hop in direct_port:
                new_fwd[dst] = direct_port[hop]
        self.fwd = new_fwd

    def handle_packet(self, port, packet):
        """Process incoming packet."""
        if packet.is_traceroute:
            if packet.dst_addr in self.fwd:
                self.send(self.fwd[packet.dst_addr], packet)
            return

        if port not in self.links_info:
            return

        data = json.loads(packet.content)
        origin = data["origin"]
        seq = data["seq"]
        links = data["links"]

        if origin == self.addr:
            return

        old = self.lsdb.get(origin)
        if old is None or seq > old[0]:
            self.lsdb[origin] = (seq, links)
            self.run_dijkstra()
            self.send_lsp(origin, seq, links, skip_port=port)

    def handle_new_link(self, port, endpoint, cost):
        """Handle new link."""
        self.links_info[port] = (endpoint, cost)
        self.update_own_lsdb()
        self.run_dijkstra()

        # Dong bo LSDB da biet cho hang xom moi
        for origin, (seq, links) in self.lsdb.items():
            if origin != self.addr:
                payload = json.dumps({"origin": origin, "seq": seq, "links": links})
                self.send(port, Packet(Packet.ROUTING, self.addr, endpoint, payload))

        seq, own_links = self.lsdb[self.addr]
        self.send_lsp(self.addr, seq, own_links)

    def handle_remove_link(self, port):
        """Handle removed link."""
        if port not in self.links_info:
            return
        del self.links_info[port]
        self.update_own_lsdb()
        self.run_dijkstra()

        seq, own_links = self.lsdb[self.addr]
        self.send_lsp(self.addr, seq, own_links)

    def handle_time(self, time_ms):
        """Handle current time."""
        if time_ms - self.last_time >= self.heartbeat_time:
            self.last_time = time_ms
            seq, own_links = self.lsdb[self.addr]
            self.send_lsp(self.addr, seq, own_links)

    def __repr__(self):
        """Representation for debugging in the network visualizer."""
        return f"LSrouter(addr={self.addr}, seq={self.seq})"
