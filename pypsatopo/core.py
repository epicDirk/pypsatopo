import logging
import re
import datetime
import pypsa
from .config import *
from .config import __project__, __version__
from .models import *
from .parser import _get_components
from .graph import _process_components, _focus
from .renderer import _represent_components
from .output import _generate_output


def generate(network, focus = None, neighbourhood = 0, bus_filter = None, generator_filter = None, load_filter = None, store_filter = None, storage_unit_filter = None, link_filter = None, line_filter = None, carrier_filter = None, negative_efficiency = True, broken_missing = False, carrier_color = None, context = False, file_output = FILE_OUTPUT, file_format = FILE_FORMAT, log = False, log_info = False, log_warning = False):
    # Configure logging based on legacy parameters
    if log:
        logging.basicConfig(level=logging.DEBUG, format="[%(levelname).3s] %(message)s")
        logger.setLevel(logging.DEBUG)
    elif log_info:
        logging.basicConfig(level=logging.INFO, format="[%(levelname).3s] %(message)s")
        logger.setLevel(logging.INFO)
    elif log_warning:
        logging.basicConfig(level=logging.WARNING, format="[%(levelname).3s] %(message)s")
        logger.setLevel(logging.WARNING)
    else:
        logger.setLevel(logging.CRITICAL)  # effectively silent

    result = list()
    visited = set()


    # check if neighbourhood is valid
    if isinstance(neighbourhood, int):
        if neighbourhood < 0:
            logger.error("The neighbourhood should be equal or greater than 0")
            return -1   # return unsuccessfully
    else:   # list
        for value in neighbourhood:
            if value < 0:
                logger.error("The neighbourhood should be equal or greater than 0")
                return -1   # return unsuccessfully


    # check if file format is valid
    if file_format not in ("svg", "png", "jpg", "gif", "pdf", "ps"):
        logger.error("The file format '%s' is not valid (acceptable formats are: 'svg', 'png', 'jpg', 'gif', 'pdf' or 'ps')!" % file_format)
        return -1   # return unsuccessfully


    # read (PyPSA) network
    if isinstance(network, str):
        logger.info("Reading file '%s' containing PyPSA-based network" % network)
        pypsa_network = pypsa.Network(network)
    else:   # pypsa.components.Network
        pypsa_network = network


    # check if bus to focus on exists in (PyPSA) network
    if focus:
        buses = pypsa_network.buses.index
        if isinstance(focus, str):
            if focus not in buses:
                logger.error("The bus '%s' to focus on does not exist!" % focus)
                return -1   # return unsuccessfully
        else:   # list
            for bus in focus:
                if bus not in buses:
                    logger.error("The bus '%s' to focus on does not exist!" % bus)
                    return -1   # return unsuccessfully


    # compile regular expressions
    bus_filter_regexp = re.compile(bus_filter) if bus_filter else None
    generator_filter_regexp = re.compile(generator_filter) if generator_filter else None
    load_filter_regexp = re.compile(load_filter) if load_filter else None
    store_filter_regexp = re.compile(store_filter) if store_filter else None
    storage_unit_filter_regexp = re.compile(storage_unit_filter) if storage_unit_filter else None
    link_filter_regexp = re.compile(link_filter) if link_filter else None
    line_filter_regexp = re.compile(line_filter) if line_filter else None
    carrier_filter_regexp = re.compile(carrier_filter) if carrier_filter else None


    # get network name
    if pypsa_network.name:
        network_name = pypsa_network.name
        logger.info("Start generating topographical representation of the network '%s'" % network_name)
    else:
        network_name = NETWORK_NAME
        logger.info("Start generating topographical representation of the network")


    # get components from (PyPSA) network
    components = _get_components(pypsa_network, focus is not None)


    # process components
    if focus:

        # focus on bus
        carriers = dict()
        if isinstance(focus, str):
            if isinstance(neighbourhood, int):
                value = neighbourhood
            else:   # list
                value = neighbourhood[0] if len(neighbourhood) else 0
            _focus(components, focus, value, bus_filter_regexp, generator_filter_regexp, load_filter_regexp, store_filter_regexp, storage_unit_filter_regexp, link_filter_regexp, line_filter_regexp, carrier_filter_regexp, negative_efficiency, broken_missing, carrier_color, context, carriers)
        else:   # list
            for i in range(len(focus)):
                bus = focus[i]
                if bus not in visited:   # skip bus as it has already been visited (processed)
                    if isinstance(neighbourhood, int):
                        value = neighbourhood
                    else:   # list
                        value = neighbourhood[i] if i < len(neighbourhood) else 0
                    _focus(components, bus, value, bus_filter_regexp, generator_filter_regexp, load_filter_regexp, store_filter_regexp, storage_unit_filter_regexp, link_filter_regexp, line_filter_regexp, carrier_filter_regexp, negative_efficiency, broken_missing, carrier_color, context, carriers)
                    visited.add(bus)


        # remove redundant (duplicated) links
        remove = dict()
        for bus, values in components.items():
            links = values.links
            for lnk in links:
                if lnk.name not in remove or lnk.selected:
                    remove[lnk.name] = [lnk.selected, False]
        for bus, values in components.items():
            links = values.links
            for i in range(len(links) - 1, -1, -1):
                lnk = links[i]
                if remove[lnk.name][0]:
                    if not lnk.selected:
                        del links[i]
                else:
                    if remove[lnk.name][1]:
                        del links[i]
                    else:
                        remove[lnk.name][1] = True


        # remove redundant (duplicated) multi-links
        remove = dict()
        for bus, values in components.items():
            multi_link_branches = values.multi_link_branches
            for branch in multi_link_branches:
                key = (branch.name, branch.bus_value)
                if key not in remove:
                    remove[key] = [False, 0, 0]
                if branch.selected:
                    remove[key][0] = True
                    remove[key][1] += 1
                else:
                    remove[key][2] += 1
        for bus, values in components.items():
            multi_link_branches = values.multi_link_branches
            for i in range(len(multi_link_branches) - 1, -1, -1):
                branch = multi_link_branches[i]
                key = (branch.name, branch.bus_value)
                if branch.selected:
                    if remove[key][0] and remove[key][1] > 1:
                        del multi_link_branches[i]
                        remove[key][1] -= 1
                else:
                    if remove[key][0] or remove[key][2] > 1:
                        del multi_link_branches[i]
                        remove[key][2] -= 1


        # remove redundant (duplicated) lines
        remove = dict()
        for bus, values in components.items():
            lines = values.lines
            for ln in lines:
                if ln.name not in remove or ln.selected:
                    remove[ln.name] = [ln.selected, False]
        for bus, values in components.items():
            lines = values.lines
            for i in range(len(lines) - 1, -1, -1):
                ln = lines[i]
                if remove[ln.name][0]:
                    if not ln.selected:
                        del lines[i]
                else:
                    if remove[ln.name][1]:
                        del lines[i]
                    else:
                        remove[ln.name][1] = True

    else:
        carriers = _process_components(components, bus_filter_regexp, generator_filter_regexp, load_filter_regexp, store_filter_regexp, storage_unit_filter_regexp, link_filter_regexp, line_filter_regexp, carrier_filter_regexp, negative_efficiency, broken_missing, carrier_color, context)


    # get DOT representation of components
    representation, buses_count, generators_count, loads_count, stores_count, storage_units_count, links_count, lines_count = _represent_components(components, carriers, negative_efficiency, broken_missing, carrier_color, context)


    # add extension to file output in case it does not have one
    if "." not in file_output:
        file_output = "%s.%s" % (file_output, file_format)


    # add metadata to digraph
    now = datetime.datetime.now()
    result.append("//")
    result.append("// Generated by %s version %s (on the %s) using the following parameters: " % (__project__, __version__, now.strftime("%Y/%m/%d at %H:%M:%S")))
    result.append("//")
    if isinstance(network, str):
        result.append("//    file_input=%s" % network)
    else:   # pypsa.components.Network
        result.append("//    file_input=None")
    result.append("//    focus=%s" % focus)
    result.append("//    neighbourhood=%s" % neighbourhood)
    result.append("//    bus_filter=%s" % bus_filter)
    result.append("//    generator_filter=%s" % generator_filter)
    result.append("//    load_filter=%s" % load_filter)
    result.append("//    store_filter=%s" % store_filter)
    result.append("//    storage_unit_filter=%s" % storage_unit_filter)
    result.append("//    link_filter=%s" % link_filter)
    result.append("//    line_filter=%s" % line_filter)
    result.append("//    carrier_filter=%s" % carrier_filter)
    result.append("//    negative_efficiency=%s" % negative_efficiency)
    result.append("//    broken_missing=%s" % broken_missing)
    result.append("//    carrier_color=%s" % carrier_color)
    result.append("//    context=%s" % context)
    result.append("//    file_output=%s" % file_output)
    result.append("//    file_format=%s" % file_format)
    result.append("//    log=%s" % log)
    result.append("//    log_info=%s" % log_info)
    result.append("//    log_warning=%s" % log_warning)
    result.append("//")
    result.append("")


    # declare digraph header
    result.append("digraph \"%s\"" % network_name)


    # open digraph body
    result.append("{")


    # configure digraph layout
    result.append("   // digraph layout")
    result.append("   margin = %.2f" % MARGIN)
    result.append("   bgcolor = \"%s\"" % BACKGROUND_COLOR)
    if network_name != "":
        result.append("   labelloc = \"t\"")
        result.append("   label = \"%s\n\n\n           \"" % network_name)
        result.append("   tooltip = \"Network: %s\nBuses: %d (out of %d)\nGenerators: %d (out of %d)\nLoads: %s (out of %d)\nStores: %d (out of %d)\nStorage units: %d (out of %d)\nLinks: %d (out of %d)\nLines: %d (out of %d)\nSnapshots: %d\"" % (network_name, buses_count, len(pypsa_network.buses), generators_count, len(pypsa_network.generators), loads_count, len(pypsa_network.loads), stores_count, len(pypsa_network.stores), storage_units_count, len(pypsa_network.storage_units), links_count, len(pypsa_network.links), lines_count, len(pypsa_network.lines), len(pypsa_network.snapshots)))
    result.append("   rankdir = \"%s\"" % RANK_DIRECTION)
    result.append("   ranksep = %.2f" % RANK_SEPARATION)
    result.append("   nodesep = %.2f" % NODE_SEPARATION)
    result.append("   splines = \"%s\"" % EDGE_STYLE)
    result.append("   node [fontname = \"%s\", fontsize = %.2f]" % (TEXT_FONT, TEXT_SIZE))
    result.append("   edge [fontname = \"%s\", fontsize = %.2f]" % (TEXT_FONT, TEXT_SIZE))
    result.append("")


    # add DOT representation of components to result
    result.extend(representation)


    # close digraph body
    result.append("}")


    # generate output files based on (PyPSA) network DOT representation
    status = _generate_output(result, file_output, file_format)


    # display info message
    if not status:
        logger.info("Finished generating topographical representation of the network!")


    # display topographical representation (only when running from Jupyter)
    if not status:
        try:
            if get_ipython().__class__.__name__ == "ZMQInteractiveShell":   # in Jupyter
                import IPython.display
                if file_format == "svg":
                    display(IPython.display.SVG(file_output))
                else:
                    display(IPython.display.Image(file_output))
        except Exception:
            pass


    return status
