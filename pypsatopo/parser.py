import re
import pandas
import pypsa
from .models import *
from .config import logger


# declare (private) global variables (these should not be overwritten by the caller)
_MISSING_BUS_COUNT = 0


def _format_series(values):
    length = len(values)
    if length == 0:
        return "[]"
    items = ", ".join("%.2f" % values.iloc[i] for i in range(min(length, 5)))
    return "[%s%s]" % (items, ", ..." if length > 5 else "")



def _get_components(network, focus):

    global _MISSING_BUS_COUNT
    _MISSING_BUS_COUNT = 0


    result = dict()


    # get buses from (PyPSA) network
    logger.info("Retrieving buses from network")
    buses = network.buses
    buses_t = getattr(network, "buses_t", None)
    for i in range(len(buses)):
        bus = buses.index[i]
        carrier = buses.carrier.iloc[i]
        unit = "MW" if buses.unit.iloc[i] == "None" else buses.unit.iloc[i]
        p_time_series = _format_series(buses_t.p[bus]) if buses_t and bus in buses_t.p else "N/A"
        result[bus] = BusData(carrier=carrier, unit=unit, p_time_series=p_time_series)


    # get generators from (PyPSA) network
    logger.info("Retrieving generators from network")
    generators = network.generators
    generators_t = getattr(network, "generators_t", None)
    for i in range(len(generators)):
        generator = generators.index[i]
        bus = generators.bus.iloc[i]
        carrier = generators.carrier.iloc[i]
        if bus in buses:
            tmp = buses.loc[bus].unit
            unit = "MW" if tmp == "None" else tmp
        else:
            unit = "MW"
        p_nom_extendable = "True" if generators.p_nom_extendable.iloc[i] else "False"
        p_nom = generators.p_nom.iloc[i]
        p_set = _format_series(generators_t.p_set[generator]) if generators_t and generator in generators_t.p_set else "%.2f" % generators.p_set.iloc[i]
        efficiency = generators.efficiency.iloc[i]
        capital_cost = generators.capital_cost.iloc[i]
        marginal_cost = _format_series(generators_t.marginal_cost[generator]) if generators_t and generator in generators_t.marginal_cost else "%.2f" % generators.marginal_cost.iloc[i]
        p_nom_opt = generators.p_nom_opt.iloc[i]
        p_time_series = _format_series(generators_t.p[generator]) if generators_t and generator in generators_t.p else "N/A"
        if bus:
            if bus in result:
                if result[bus].missing:
                    logger.warning("Generator '%s' connects to bus '%s' which does not exist" % (generator, bus))
            else:
                logger.warning("Generator '%s' connects to bus '%s' which does not exist" % (generator, bus))
                result[bus] = BusData(missing=True)
        else:
            logger.warning("Generator '%s' does not have a bus specified" % generator)
            bus = "bus #%d" % _MISSING_BUS_COUNT
            _MISSING_BUS_COUNT += 1
            result[bus] = BusData(missing=True)
        result[bus].generators.append(GeneratorData(name=generator, carrier=carrier, unit=unit, p_nom_extendable=p_nom_extendable, p_nom=p_nom, p_set=p_set, efficiency=efficiency, capital_cost=capital_cost, marginal_cost=marginal_cost, p_nom_opt=p_nom_opt, p_time_series=p_time_series))


    # get loads from (PyPSA) network
    logger.info("Retrieving loads from network")
    loads = network.loads
    loads_t = getattr(network, "loads_t", None)
    for i in range(len(loads)):
        load = loads.index[i]
        bus = loads.bus.iloc[i]
        carrier = loads.carrier.iloc[i]
        if bus in buses:
            tmp = buses.loc[bus].unit
            unit = "MW" if tmp == "None" else tmp
        else:
            unit = "MW"
        p_set = _format_series(loads_t.p_set[load]) if loads_t and load in loads_t.p_set else "%.2f" % loads.p_set.iloc[i]
        if bus:
            if bus in result:
                if result[bus].missing:
                    logger.warning("Load '%s' connects to bus '%s' which does not exist" % (load, bus))
            else:
                logger.warning("Load '%s' connects to bus '%s' which does not exist" % (load, bus))
                result[bus] = BusData(missing=True)
        else:
            logger.warning("Load '%s' does not have a bus specified" % load)
            bus = "bus #%d" % _MISSING_BUS_COUNT
            _MISSING_BUS_COUNT += 1
            result[bus] = BusData(missing=True)
        result[bus].loads.append(LoadData(name=load, carrier=carrier, unit=unit, p_set=p_set))


    # get stores from (PyPSA) network
    logger.info("Retrieving stores from network")
    stores = network.stores
    stores_t = getattr(network, "stores_t", None)
    for i in range(len(stores)):
        store = stores.index[i]
        bus = stores.bus.iloc[i]
        carrier = stores.carrier.iloc[i]
        if bus in buses:
            tmp = buses.loc[bus].unit
            unit = "MW" if tmp == "None" else tmp
        else:
            unit = "MW"
        e_nom_extendable = "True" if stores.e_nom_extendable.iloc[i] else "False"
        e_nom = stores.e_nom.iloc[i]
        p_set = _format_series(stores_t.p_set[store]) if stores_t and store in stores_t.p_set else "%.2f" % stores.p_set.iloc[i]
        e_cyclic = "True" if stores.e_cyclic.iloc[i] else "False"
        capital_cost = stores.capital_cost.iloc[i]
        marginal_cost = _format_series(stores_t.marginal_cost[store]) if stores_t and store in stores_t.marginal_cost else "%.2f" % stores.marginal_cost.iloc[i]
        e_nom_opt = stores.e_nom_opt.iloc[i]
        e_time_series = _format_series(stores_t.e[store]) if stores_t and store in stores_t.p else "N/A"
        p_time_series = _format_series(stores_t.p[store]) if stores_t and store in stores_t.p else "N/A"
        if bus:
            if bus in result:
                if result[bus].missing:
                    logger.warning("Store '%s' connects to bus '%s' which does not exist" % (store, bus))
            else:
                logger.warning("Store '%s' connects to bus '%s' which does not exist" % (store, bus))
                result[bus] = BusData(missing=True)
        else:
            logger.warning("Store '%s' does not have a bus specified" % store)
            bus = "bus #%d" % _MISSING_BUS_COUNT
            _MISSING_BUS_COUNT += 1
            result[bus] = BusData(missing=True)
        result[bus].stores.append(StoreData(name=store, carrier=carrier, unit=unit, e_nom_extendable=e_nom_extendable, e_nom=e_nom, p_set=p_set, e_cyclic=e_cyclic, capital_cost=capital_cost, marginal_cost=marginal_cost, e_nom_opt=e_nom_opt, e_time_series=e_time_series, p_time_series=p_time_series))


    # get storage units from (PyPSA) network
    logger.info("Retrieving storage units from network")
    storage_units = network.storage_units
    storage_units_t = getattr(network, "storage_units_t", None)
    for i in range(len(storage_units)):
        storage_unit = storage_units.index[i]
        bus = storage_units.bus.iloc[i]
        carrier = storage_units.carrier.iloc[i]
        if bus in buses:
            tmp = buses.loc[bus].unit
            unit = "MW" if tmp == "None" else tmp
        else:
            unit = "MW"
        p_nom_extendable = "True" if storage_units.p_nom_extendable.iloc[i] else "False"
        p_nom = storage_units.p_nom.iloc[i]
        p_set = _format_series(storage_units_t.p_set[storage_unit]) if storage_units_t and storage_unit in storage_units_t.p_set else "%.2f" % storage_units.p_set.iloc[i]
        cyclic_state_charge = "True" if storage_units.cyclic_state_of_charge.iloc[i] else "False"
        capital_cost = storage_units.capital_cost.iloc[i]
        marginal_cost = _format_series(storage_units_t.marginal_cost[storage_unit]) if storage_units_t and storage_unit in storage_units_t.marginal_cost else "%.2f" % storage_units.marginal_cost.iloc[i]
        p_nom_opt = storage_units.p_nom_opt.iloc[i]
        p_time_series = _format_series(storage_units_t.p[storage_unit]) if storage_units_t and storage_unit in storage_units_t.p else "N/A"
        if bus:
            if bus in result:
                if result[bus].missing:
                    logger.warning("Storage unit '%s' connects to bus '%s' which does not exist" % (storage_unit, bus))
            else:
                logger.warning("Storage unit '%s' connects to bus '%s' which does not exist" % (storage_unit, bus))
                result[bus] = BusData(missing=True)
        else:
            logger.warning("Storage unit '%s' does not have a bus specified" % storage_unit)
            bus = "bus #%d" % _MISSING_BUS_COUNT
            _MISSING_BUS_COUNT += 1
            result[bus] = BusData(missing=True)
        result[bus].storage_units.append(StorageUnitData(name=storage_unit, carrier=carrier, unit=unit, p_nom_extendable=p_nom_extendable, p_nom=p_nom, p_set=p_set, cyclic_state_charge=cyclic_state_charge, capital_cost=capital_cost, marginal_cost=marginal_cost, p_nom_opt=p_nom_opt, p_time_series=p_time_series))


    # get declared buses that links connect to
    logger.info("Retrieving links from network")
    links = network.links
    links_t = getattr(network, "links_t", None)
    bus_regexp = re.compile("^bus[0-9]+$")
    declared_buses = list()
    for column in links.columns:
        if bus_regexp.match(column):
            declared_buses.append(column)


    # get declared efficiencies that links have
    efficiency_regexp = re.compile("^efficiency[0-9]*$")
    declared_efficiencies = set()
    for column in links.columns:
        if efficiency_regexp.match(column):
            if column == "efficiency":
                declared_efficiencies.add("0")
            else:
                declared_efficiencies.add(column[10:])


    # loop through existing links
    for i in range(len(links)):

        # get specified buses (from declared buses) that the link connects to as well as efficiency values
        link = links.iloc[i]
        specified_buses = dict()
        for bus in declared_buses:
            value = link[bus]
            if not pandas.isna(value):
                number = bus[3:]
                if number == "0":
                    efficiency = 1.0
                elif number == "1":
                    if "0" in declared_efficiencies:
                        efficiency = link["efficiency"]
                        if pandas.isna(efficiency):
                            efficiency = 1.0
                    else:
                        efficiency = 1.0
                elif number in declared_efficiencies:
                    if link["bus%s" % number].strip() == "":
                        continue
                    efficiency = link["efficiency%s" % number]
                    if pandas.isna(efficiency):
                        efficiency = 1.0
                else:
                    efficiency = 1.0
                specified_buses[bus] = [value, efficiency]


        # process link
        if len(specified_buses) < 3:   # mono-link

            # process mono-link
            link = links.index[i]
            bus0 = links.bus0.iloc[i]
            bus1 = links.bus1.iloc[i]
            carrier = links.carrier.iloc[i]
            p_nom_extendable = "True" if links.p_nom_extendable.iloc[i] else "False"
            p_nom = links.p_nom.iloc[i]
            efficiency = links.efficiency.iloc[i]
            capital_cost = links.capital_cost.iloc[i]
            marginal_cost = _format_series(links_t.marginal_cost[link]) if links_t and link in links_t.marginal_cost else "%.2f" % links.marginal_cost.iloc[i]
            p_nom_opt = links.p_nom_opt.iloc[i]
            p0_time_series = _format_series(links_t.p0[link]) if links_t and link in links_t.p0 else "N/A"
            p1_time_series = _format_series(links_t.p1[link]) if links_t and link in links_t.p1 else "N/A"
            bidirectional = (efficiency == 1 and links.marginal_cost.iloc[i] == 0 and links.p_min_pu.iloc[i] == -1)
            if bus0:
                if bus0 in result:
                    if result[bus0].missing:
                        logger.warning("Link '%s' connects to bus '%s' (bus0) which does not exist" % (link, bus0))
                    missing0 = result[bus0].missing
                else:
                    logger.warning("Link '%s' connects to bus '%s' (bus0) which does not exist" % (link, bus0))
                    result[bus0] = BusData(missing=True)
                    missing0 = True
            else:
                logger.warning("Link '%s' does not have bus0 specified" % link)
                bus0 = "bus #%d" % _MISSING_BUS_COUNT
                _MISSING_BUS_COUNT += 1
                result[bus0] = BusData(missing=True)
                missing0 = True
            if bus1:
                if bus1 in result:
                    if result[bus1].missing:
                        logger.warning("Link '%s' connects to bus '%s' (bus1) which does not exist" % (link, bus1))
                    missing1 = result[bus1].missing
                else:
                    logger.warning("Link '%s' connects to bus '%s' (bus1) which does not exist" % (link, bus1))
                    result[bus1] = BusData(missing=True)
                    missing1 = True
            else:
                logger.warning("Link '%s' does not have bus1 specified" % link)
                bus1 = "bus #%d" % _MISSING_BUS_COUNT
                _MISSING_BUS_COUNT += 1
                result[bus1] = BusData(missing=True)
                missing1 = True
            result[bus0].links.append(LinkData(name=link, bus_to=bus1, carrier=carrier, p_nom_extendable=p_nom_extendable, p_nom=p_nom, efficiency=efficiency, capital_cost=capital_cost, marginal_cost=marginal_cost, p_nom_opt=p_nom_opt, p0_time_series=p0_time_series, p1_time_series=p1_time_series, bidirectional=bidirectional, direction=True, missing=missing0 or missing1))
            if focus:
                result[bus1].links.append(LinkData(name=link, bus_to=bus0, carrier=carrier, p_nom_extendable=p_nom_extendable, p_nom=p_nom, efficiency=efficiency, capital_cost=capital_cost, marginal_cost=marginal_cost, p_nom_opt=p_nom_opt, p0_time_series=p0_time_series, p1_time_series=p1_time_series, bidirectional=bidirectional, direction=False, missing=missing0 or missing1))

        else:   # multi-link

            # check that buses that the link connects to exist
            missing = 0
            for key, value in specified_buses.items():
                bus_value, bus_efficiency = value
                if bus_value:
                    if bus_value in result:
                        if result[bus_value].missing:
                            logger.warning("Link '%s' connects to bus '%s' (%s) which does not exist" % (links.index[i], bus_value, key))
                            if key != "bus0":
                                missing += 1
                    else:
                        logger.warning("Link '%s' connects to bus '%s' (%s) which does not exist" % (links.index[i], bus_value, key))
                        result[bus_value] = BusData(missing=True)
                        if key != "bus0":
                            missing += 1
                else:
                    logger.warning("Link '%s' does not have %s specified" % (links.index[i], key))
                    bus_value = "bus #%d" % _MISSING_BUS_COUNT
                    _MISSING_BUS_COUNT += 1
                    result[bus_value] = BusData(missing=True)
                    value[0] = bus_value
                    if key != "bus0":
                        missing += 1


            # process multi-link
            link = links.index[i]
            carrier = links.carrier.iloc[i]
            p_nom_extendable = "True" if links.p_nom_extendable.iloc[i] else "False"
            p_nom = links.p_nom.iloc[i]
            capital_cost = links.capital_cost.iloc[i]
            marginal_cost = _format_series(links_t.marginal_cost[link]) if links_t and link in links_t.marginal_cost else "%.2f" % links.marginal_cost.iloc[i]
            p_nom_opt = links.p_nom_opt.iloc[i]
            p0_time_series = _format_series(links_t.p0[link]) if links_t and link in links_t.p0 else "N/A"
            bus0_value, bus0_efficiency = specified_buses["bus0"]
            index = len(result[bus0_value].multi_link_trunks)
            bus_to = []
            bus_to_efficiencies = []
            for key, value in specified_buses.items():
                bus_value, bus_efficiency = value
                if key != "bus0":
                    bus_to.append("To: %s (%s)" % (bus_value, key))
                    bus_to_efficiencies.append("Efficiency: %.2f (%s)" % (bus_efficiency, key))
                    px = "p%s" % key[3:]
                    px_time_series = _format_series(links_t[px][link]) if links_t and px in links_t and link in links_t[px] else "N/A"
                    result[bus0_value].multi_link_branches.append(MultiLinkBranchData(name=link, bus_to=bus_value, bus_value=key, carrier=carrier, p_nom_extendable=p_nom_extendable, p_nom=p_nom, efficiency=bus_efficiency, capital_cost=capital_cost, marginal_cost=marginal_cost, p_nom_opt=p_nom_opt, p0_time_series=p0_time_series, px=px, px_time_series=px_time_series, index=index, direction=True))
                    if focus:
                        result[bus_value].multi_link_branches.append(MultiLinkBranchData(name=link, bus_to=bus0_value, bus_value=key, carrier=carrier, p_nom_extendable=p_nom_extendable, p_nom=p_nom, efficiency=bus_efficiency, capital_cost=capital_cost, marginal_cost=marginal_cost, p_nom_opt=p_nom_opt, p0_time_series=p0_time_series, px=px, px_time_series=px_time_series, index=index, direction=False))
            result[bus0_value].multi_link_trunks.append(MultiLinkTrunkData(name=link, bus_to=bus_to, bus_to_efficiencies=bus_to_efficiencies, carrier=carrier, p_nom_extendable=p_nom_extendable, p_nom=p_nom, capital_cost=capital_cost, marginal_cost=marginal_cost, p_nom_opt=p_nom_opt, p0_time_series=p0_time_series, count=len(specified_buses) - 1, missing_count=missing))


    # get lines from (PyPSA) network
    logger.info("Retrieving lines from network")
    lines = network.lines
    lines_t = getattr(network, "lines_t", None)
    for i in range(len(lines)):
        line = lines.index[i]
        bus0 = lines.bus0.iloc[i]
        bus1 = lines.bus1.iloc[i]
        carrier = lines.carrier.iloc[i]
        s_nom_extendable = "True" if lines.s_nom_extendable.iloc[i] else "False"
        s_nom = lines.s_nom.iloc[i]
        capital_cost = lines.capital_cost.iloc[i]
        s_nom_opt = lines.s_nom_opt.iloc[i]
        p0_time_series = _format_series(lines_t.p0[line]) if lines_t and line in lines_t.p0 else "N/A"
        p1_time_series = _format_series(lines_t.p1[line]) if lines_t and line in lines_t.p1 else "N/A"
        if bus0:
            if bus0 in result:
                if result[bus0].missing:
                    logger.warning("Line '%s' connects to bus '%s' (bus0) which does not exist" % (line, bus0))
                missing0 = result[bus0].missing
            else:
                logger.warning("Line '%s' connects to bus '%s' (bus0) which does not exist" % (line, bus0))
                result[bus0] = BusData(missing=True)
                missing0 = True
        else:
            logger.warning("Line '%s' does not have bus0 specified" % line)
            bus0 = "bus #%d" % _MISSING_BUS_COUNT
            _MISSING_BUS_COUNT += 1
            result[bus0] = BusData(missing=True)
            missing0 = True
        if bus1:
            if bus1 in result:
                if result[bus1].missing:
                    logger.warning("Line '%s' connects to bus '%s' (bus1) which does not exist" % (line, bus1))
                missing1 = result[bus1].missing
            else:
                logger.warning("Line '%s' connects to bus '%s' (bus1) which does not exist" % (line, bus1))
                result[bus1] = BusData(missing=True)
                missing1 = True
        else:
            logger.warning("Line '%s' does not have bus1 specified" % line)
            bus1 = "bus #%d" % _MISSING_BUS_COUNT
            _MISSING_BUS_COUNT += 1
            result[bus1] = BusData(missing=True)
            missing1 = True
        result[bus0].lines.append(LineData(name=line, bus1=bus1, carrier=carrier, s_nom_extendable=s_nom_extendable, s_nom=s_nom, capital_cost=capital_cost, s_nom_opt=s_nom_opt, p0_time_series=p0_time_series, p1_time_series=p1_time_series, direction=True, missing=missing0 or missing1))
        if focus:
            result[bus1].lines.append(LineData(name=line, bus1=bus0, carrier=carrier, s_nom_extendable=s_nom_extendable, s_nom=s_nom, capital_cost=capital_cost, s_nom_opt=s_nom_opt, p0_time_series=p0_time_series, p1_time_series=p1_time_series, direction=False, missing=missing0 or missing1))


    return result
