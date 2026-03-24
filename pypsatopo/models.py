from dataclasses import dataclass, field


@dataclass
class GeneratorData:
    name: str
    carrier: str
    unit: str
    p_nom_extendable: str
    p_nom: float
    p_set: str
    efficiency: float
    capital_cost: float
    marginal_cost: str
    p_nom_opt: float
    p_time_series: str
    selected: bool = False

@dataclass
class LoadData:
    name: str
    carrier: str
    unit: str
    p_set: str
    selected: bool = False

@dataclass
class StoreData:
    name: str
    carrier: str
    unit: str
    e_nom_extendable: str
    e_nom: float
    p_set: str
    e_cyclic: str
    capital_cost: float
    marginal_cost: str
    e_nom_opt: float
    e_time_series: str
    p_time_series: str
    selected: bool = False

@dataclass
class StorageUnitData:
    name: str
    carrier: str
    unit: str
    p_nom_extendable: str
    p_nom: float
    p_set: str
    cyclic_state_charge: str
    capital_cost: float
    marginal_cost: str
    p_nom_opt: float
    p_time_series: str
    selected: bool = False

@dataclass
class LinkData:
    name: str
    bus_to: str
    carrier: str
    p_nom_extendable: str
    p_nom: float
    efficiency: float
    capital_cost: float
    marginal_cost: str
    p_nom_opt: float
    p0_time_series: str
    p1_time_series: str
    bidirectional: bool
    direction: bool
    missing: bool
    selected: bool = False

@dataclass
class MultiLinkTrunkData:
    name: str
    bus_to: list
    bus_to_efficiencies: list
    carrier: str
    p_nom_extendable: str
    p_nom: float
    capital_cost: float
    marginal_cost: str
    p_nom_opt: float
    p0_time_series: str
    count: int
    missing_count: int
    selected: bool = False

@dataclass
class MultiLinkBranchData:
    name: str
    bus_to: str
    bus_value: str
    carrier: str
    p_nom_extendable: str
    p_nom: float
    efficiency: float
    capital_cost: float
    marginal_cost: str
    p_nom_opt: float
    p0_time_series: str
    px: str
    px_time_series: str
    index: int
    direction: bool
    selected: bool = False

@dataclass
class LineData:
    name: str
    bus1: str
    carrier: str
    s_nom_extendable: str
    s_nom: float
    capital_cost: float
    s_nom_opt: float
    p0_time_series: str
    p1_time_series: str
    direction: bool
    missing: bool
    selected: bool = False

@dataclass
class BusData:
    carrier: str = ""
    unit: str = ""
    p_time_series: str = ""
    missing: bool = False
    selected: bool = False
    generators: list = field(default_factory=list)
    loads: list = field(default_factory=list)
    stores: list = field(default_factory=list)
    storage_units: list = field(default_factory=list)
    links: list = field(default_factory=list)
    multi_link_trunks: list = field(default_factory=list)
    multi_link_branches: list = field(default_factory=list)
    lines: list = field(default_factory=list)
    generators_count: int = 0
    loads_count: int = 0
    stores_count: int = 0
    storage_units_count: int = 0
    incoming_links_count: int = 0
    outgoing_links_count: int = 0
    lines_count: int = 0
