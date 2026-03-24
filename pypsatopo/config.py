import logging


__project__ = "PyPSATopo"
__version__ = "1.1.3"
__description__ = "PyPSATopo is a tool that allows generating the topographical representation of any arbitrary PyPSA-based network"
__license__ = "BSD 3-Clause"
__author__ = "Energy Systems Group at Aarhus University (Denmark)"
__contact__ = "ricardo.fernandes@mpe.au.dk"
__status__ = "Development"


logger = logging.getLogger("pypsatopo")


# declare (public) global variables (these may be overwritten by the caller to adjust/personalize the topographical representation of the PyPSA-based network)
DOT_REPRESENTATION = {
    "BUS": (
        '   "%s (bus)" [label = <<font color = "%s">%s</font>>, '
        'tooltip = "Bus: %s\nCarrier: %s\nUnit: %s\n'
        'Generators: %d\nLoads: %d\nStores: %d\n'
        'Storage units: %d\nIncoming links: %d\n'
        'Outgoing links: %d\nLines: %d\n\n'
        'Power time series: %s %s", '
        'shape = "underline", width = %.2f, height = 0.30, '
        'style = "setlinewidth(%.2f)", color = "%s"]'
    ),
    "MISSING_BUS": (
        '   "%s (bus)" [label = <<font color = "%s">%s</font>>, '
        'tooltip = "Bus: %s (missing)\n'
        'Generators: %d\nLoads: %d\nStores: %d\n'
        'Storage units: %d\nIncoming links: %d\n'
        'Outgoing links: %d\nLines: %d\n\n'
        'Power time series: N/A %s", '
        'shape = "underline", width = %.2f, height = 0.30, '
        'style = "setlinewidth(%.2f), dashed", color = "%s"]'
    ),
    "GENERATOR": (
        '   "%s (generator)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Generator: %s\nBus: %s\nCarrier: %s\n'
        'Extendable nominal power: %s\n'
        'Nominal power: %.2f %s\nPower set: %s %s\n'
        'Efficiency: %.2f\n'
        'Capital cost: %.2f currency/%s\n'
        'Marginal cost: %s currency/%sh\n\n'
        'Optimised nominal power: %.2f %s\n'
        'Power time series: %s %s", '
        'shape = "circle", width = %.2f, '
        'style = "setlinewidth(%.2f)", color = "%s"]'
        '   "%s (generator)" -> "%s (bus)" '
        '[style = "setlinewidth(%.2f)", '
        'color = "%s", arrowhead = "none"]'
    ),
    "LOAD": (
        '   "%s (load)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Load: %s\nBus: %s\nCarrier: %s\n'
        'Power set: %s %s", '
        'shape = "invtriangle", width = %.2f, '
        'height = %.2f, '
        'style = "setlinewidth(%.2f)", color = "%s"]'
        '   "%s (bus)" -> "%s (load)" '
        '[style = "setlinewidth(%.2f)", '
        'color = "%s", arrowhead = "none"]'
    ),
    "STORE": (
        '   "%s (store)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Store: %s\nBus: %s\nCarrier: %s\n'
        'Extendable nominal energy: %s\n'
        'Nominal energy: %.2f %sh\nPower set: %s %s\n'
        'Cyclic energy: %s\n'
        'Capital cost: %.2f currency/%s\n'
        'Marginal cost: %s currency/%sh\n\n'
        'Optimised nominal energy: %.2f %sh\n'
        'Energy time series: %s %sh\n'
        'Power time series: %s %s", '
        'shape = "box", width = %.2f, '
        'style = "setlinewidth(%.2f)", color = "%s"]'
        '   "%s (bus)" -> "%s (store)" '
        '[style = "setlinewidth(%.2f)", '
        'color = "%s", arrowhead = "none"]'
    ),
    "STORAGE_UNIT": (
        '   "%s (storage unit)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Storage unit: %s\nBus: %s\n'
        'Carrier: %s\nExtendable nominal power: %s\n'
        'Nominal power: %.2f %s\nPower set: %s %s\n'
        'Charge cyclic state: %s\n'
        'Capital cost: %.2f currency/%s\n'
        'Marginal cost: %s currency/%sh\n\n'
        'Optimised nominal power: %.2f %s\n'
        'Power time series: %s %s", '
        'shape = "parallelogram", width = %.2f, '
        'style = "setlinewidth(%.2f)", color = "%s"]'
        '   "%s (bus)" -> "%s (storage unit)" '
        '[style = "setlinewidth(%.2f)", '
        'color = "%s", arrowhead = "none"]'
    ),
    "LINK": (
        '   "%s (bus)" -> "%s (bus)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Link: %s\nFrom: %s\nTo: %s\n'
        'Carrier: %s\nExtendable nominal power: %s\n'
        'Nominal power: %.2f MW\nEfficiency: %.2f\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: %.2f MW\n'
        'Power time series (%s): %s MW\n'
        'Power time series (%s): %s MW", '
        'style = "setlinewidth(%.2f)", color = "%s", '
        'arrowhead = "%s", arrowsize = %.2f]'
    ),
    "BROKEN_LINK": (
        '   "%s (bus)" -> "%s (bus)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Link: %s\nFrom: %s\nTo: %s\n'
        'Carrier: %s\nExtendable nominal power: %s\n'
        'Nominal power: %.2f MW\nEfficiency: %.2f\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: 0.00 MW\n'
        'Power time series (%s): N/A MW\n'
        'Power time series (%s): N/A MW", '
        'style = "setlinewidth(%.2f), dashed", '
        'color = "%s", '
        'arrowhead = "%s", arrowsize = %.2f]'
    ),
    "BIDIRECTIONAL_LINK": (
        '   "%s (bus)" -> "%s (bus)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Bidirectional link: %s\n'
        'From: %s\nTo: %s\nCarrier: %s\n'
        'Extendable nominal power: %s\n'
        'Nominal power: %.2f MW\nEfficiency: 1.00\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: %.2f MW\n'
        'Power time series (p0): %s MW\n'
        'Power time series (p1): %s MW", '
        'style = "setlinewidth(%.2f)", color = "%s", '
        'arrowhead = "%s", arrowtail = "%s", '
        'arrowsize = %.2f, dir = "both"]'
    ),
    "BROKEN_BIDIRECTIONAL_LINK": (
        '   "%s (bus)" -> "%s (bus)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Bidirectional link: %s\n'
        'From: %s\nTo: %s\nCarrier: %s\n'
        'Extendable nominal power: %s\n'
        'Nominal power: %.2f MW\nEfficiency: 1.00\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: 0.00 MW\n'
        'Power time series (p0): N/A MW\n'
        'Power time series (p1): N/A MW", '
        'style = "setlinewidth(%.2f), dashed", '
        'color = "%s", '
        'arrowhead = "%s", arrowtail = "%s", '
        'arrowsize = %.2f, dir = "both"]'
    ),
    "MULTI_LINK_POINT": (
        '   "%s (multi-link)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Multi-link: %s\n'
        'From: %s (bus0)\n%s\n%s\nCarrier: %s\n'
        'Extendable nominal energy: %s\n'
        'Nominal power: %.2f MW\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: %.2f MW\n'
        'Power time series (p0): %s MW", '
        'shape = "point", width = %.2f, color = "%s"]'
    ),
    "MULTI_LINK_TRUNK": (
        '   "%s (bus)" -> "%s (multi-link)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Multi-link: %s\n'
        'From: %s (bus0)\n%s\n%s\nCarrier: %s\n'
        'Extendable nominal power: %s\n'
        'Nominal power: %.2f MW\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: %.2f MW\n'
        'Power time series (p0): %s MW", '
        'style = "setlinewidth(%.2f)", color = "%s", '
        'arrowhead = "none"]'
    ),
    "BROKEN_MULTI_LINK_TRUNK": (
        '   "%s (bus)" -> "%s (multi-link)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Multi-link: %s\n'
        'From: %s (bus0)\n%s\n%s\nCarrier: %s\n'
        'Extendable nominal power: %s\n'
        'Nominal power: %.2f MW\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: 0.00 MW\n'
        'Power time series (p0): N/A MW", '
        'style = "setlinewidth(%.2f), dashed", '
        'color = "%s", arrowhead = "none"]'
    ),
    "MULTI_LINK_BRANCH": (
        '   "%s" -> "%s" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Multi-link: %s\nFrom: %s\nTo: %s\n'
        'Carrier: %s\nExtendable nominal power: %s\n'
        'Nominal power: %.2f MW\nEfficiency: %.2f\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: %.2f MW\n'
        'Power time series (%s): %s MW\n'
        'Power time series (%s): %s MW", '
        'style = "setlinewidth(%.2f)", color = "%s", '
        'arrowhead = "%s", arrowsize = %.2f]'
    ),
    "BROKEN_MULTI_LINK_BRANCH": (
        '   "%s" -> "%s" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Multi-link: %s\nFrom: %s\nTo: %s\n'
        'Carrier: %s\nExtendable nominal power: %s\n'
        'Nominal power: %.2f MW\nEfficiency: %.2f\n'
        'Capital cost: %.2f currency/MW\n'
        'Marginal cost: %s currency/MWh\n\n'
        'Optimised nominal power: 0.00 MW\n'
        'Power time series (%s): %s MW\n'
        'Power time series (%s): %s MW", '
        'style = "setlinewidth(%.2f), dashed", '
        'color = "%s", '
        'arrowhead = "%s", arrowsize = %.2f]'
    ),
    "LINE": (
        '   "%s (bus)" -> "%s (bus)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Line: %s\nBus0: %s\nBus1: %s\n'
        'Carrier: %s\nExtendable nominal power: %s\n'
        'Nominal power: %.2f MVA\n'
        'Capital cost: %.2f currency/MVA\n\n'
        'Optimised nominal power: %.2f MVA\n'
        'Power time series (p0): %s MW\n'
        'Power time series (p1): %s MW", '
        'style = "setlinewidth(%.2f)", color = "%s", '
        'arrowhead = "%s", arrowtail = "%s", '
        'arrowsize = %.2f, dir = "both"]'
    ),
    "BROKEN_LINE": (
        '   "%s (bus)" -> "%s (bus)" '
        '[label = <<font color = "%s">%s</font>>, '
        'tooltip = "Line: %s\nBus0: %s\nBus1: %s\n'
        'Carrier: %s\nExtendable nominal power: %s\n'
        'Nominal power: %.2f MVA\n'
        'Capital cost: %.2f currency/MVA\n\n'
        'Optimised nominal power: 0.00 MVA\n'
        'Power time series (p0): N/A MW\n'
        'Power time series (p1): N/A MW", '
        'style = "setlinewidth(%.2f), dashed", '
        'color = "%s", '
        'arrowhead = "%s", arrowtail = "%s", '
        'arrowsize = %.2f, dir = "both"]'
    ),
}
FILE_OUTPUT = "topography.svg"
FILE_FORMAT = "svg"   # acceptable values are: "svg", "png", "jpg", "gif", "pdf" and "ps"
MARGIN = 0.0
BACKGROUND_COLOR = "transparent"
NETWORK_NAME = "My Network"
RANK_DIRECTION = "TB"   # acceptable values are: "TB" (top to bottom), "BT" (bottom to top), "LR" (left to right) and "RL" (right to left)
RANK_SEPARATION = 1.0
NODE_SEPARATION = 1.0
EDGE_STYLE = "polyline"   # acceptable values are: "polyline", "curved", "ortho" and "none"
TEXT_FONT = "Courier New"
TEXT_SIZE = 8.0
TEXT_COLOR = "red"
BUS_MINIMUM_WIDTH = 3.3
BUS_THICKNESS = 7.3
BUS_COLOR = "black"
GENERATOR_MINIMUM_WIDTH = 1.1
GENERATOR_THICKNESS = 2.0
GENERATOR_COLOR = "black"
LOAD_MINIMUM_WIDTH = 1.5
LOAD_MINIMUM_HEIGHT = 1.2
LOAD_THICKNESS = 2.0
LOAD_COLOR = "black"
STORE_MINIMUM_WIDTH = 1.4
STORE_THICKNESS = 2.0
STORE_COLOR = "black"
STORAGE_UNIT_MINIMUM_WIDTH = 1.8
STORAGE_UNIT_THICKNESS = 2.0
STORAGE_UNIT_COLOR = "black"
LINK_THICKNESS = 1.5
LINK_COLOR = "black"
LINK_ARROW_SHAPE = "vee"   # acceptable values are: "vee", "normal", "onormal", "diamond", "odiamond", "curve" and "none"
LINK_ARROW_SIZE = 1.2
MULTI_LINK_POINT_WIDTH = 0.06
LINE_THICKNESS = 1.5
LINE_COLOR = "black"
LINE_ARROW_SHAPE = "diamond"   # acceptable values are: "vee", "normal", "onormal", "diamond", "odiamond", "curve" and "none"
LINE_ARROW_SIZE = 1.2
BROKEN_MISSING_COLOR = "grey60"
FADED_TEXT_COLOR = "#ffb0b0"
FADED_COMPONENT_COLOR = "grey90"
