from dataclasses import dataclass

import plotly.graph_objects as go


def _side_legend(fig, x=1.02):
    """
    Legend at the right side of the plot. Clicking an entry shows/hides its trace,
    double clicking isolates it. Left alone for plots with fewer than two traces.
    `x` can be raised for plots that have a second y axis on the right.
    """
    if len(fig.data) > 1:
        fig.update_layout(
            showlegend=True,
            legend={
                'orientation': 'v',
                'x': x,
                'xanchor': 'left',
                'y': 1,
                'yanchor': 'top',
            },
        )
    return fig


def _unit_str(quantity):
    """Unit of a quantity as string, an empty string if it has no (or no) unit."""
    units = getattr(quantity, 'units', None)
    if units is None:
        return ''
    return f'{units:~P}'


def _axis_title(label, unit):
    return f'{label} ({unit or "a.u."})'


def _units_label(label, quantity):
    """Return 'label (unit)' if the quantity carries units, otherwise 'label'."""
    units = getattr(quantity, 'units', None)
    if units is None:
        return label
    try:
        return f'{label} ({units:~P})'
    except (TypeError, ValueError):
        return label


def group_by_unit(quantities):
    """
    Group a dict {name: quantity} by the unit of the quantities. Quantities that
    are None are skipped. Returns {unit string: {name: quantity}}, the order of the
    input is kept.
    """
    groups = {}
    for name, quantity in quantities.items():
        if quantity is None:
            continue
        groups.setdefault(_unit_str(quantity), {})[name] = quantity
    return groups


@dataclass
class AxisOptions:
    """
    Optional settings of the axes of a plot. `y_label` is the label of the y
    axis (default: the name of the quantity if there is just one), `y_type`
    the type of the y axis (e.g. 'log') and `x_title` replaces the automatic
    title of the x axis ("<x_label> (<unit>)"), e.g. for dates that have no
    unit.
    """

    y_label: str | None = None
    y_type: str | None = None
    x_title: str | None = None


def make_multi_quantity_plot(title, x, x_label, quantities, options=None):
    """
    One graph with a trace for every entry of `quantities` ({name: quantity})
    over `x`. The quantities are expected to share their unit, the unit of the
    first one is used for the y axis. `options` (an `AxisOptions`) optionally
    adjusts the axes. Empty figure if there is nothing to plot.
    """
    options = options or AxisOptions()
    fig = go.Figure().update_layout(title_text=title)
    quantities = {
        name: values
        for name, values in (quantities or {}).items()
        if values is not None
    }
    if x is None or len(x) == 0 or not quantities:
        return fig
    for name, values in quantities.items():
        fig.add_trace(
            go.Scatter(
                name=name,
                x=x,
                y=values,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )
    unit = _unit_str(next(iter(quantities.values())))
    y_label = options.y_label
    if y_label is None and len(quantities) == 1:
        y_label = next(iter(quantities))
    yaxis = {
        'fixedrange': False,
        'title': _axis_title(y_label, unit) if y_label else (unit or 'a.u.'),
    }
    if options.y_type:
        yaxis['type'] = options.y_type
    fig.update_layout(
        title_text=title,
        xaxis={
            'fixedrange': False,
            'title': options.x_title or _axis_title(x_label, _unit_str(x)),
        },
        yaxis=yaxis,
        hovermode='x unified',
    )
    return _side_legend(fig)


def make_plots_by_unit(x, x_label, quantities, titles=None):
    """
    Plot all `quantities` ({name: quantity}) over `x`, with one graph per unit:
    quantities sharing a unit end up in the same graph.

    `titles` optionally maps a unit string (e.g. 'V') to the label of that graph,
    graphs without an entry are named after their quantity (single trace) or
    after their unit.

    Returns a list of (label, figure), graphs without data are left out.
    """
    titles = titles or {}
    plots = []
    if x is None:
        return plots
    for unit, group in group_by_unit(quantities).items():
        if unit in titles:
            label = titles[unit]
        elif len(group) == 1:
            label = next(iter(group))
        else:
            label = f'Quantities in {unit or "a.u."}'
        options = AxisOptions(y_label=titles.get(unit))
        fig = make_multi_quantity_plot(
            f'{label} over {x_label}', x, x_label, group, options
        )
        if fig.data:
            plots.append((label, fig))
    return plots


def make_cycles_plot(cycles, quantity_names, title, labels, names=None):
    """
    Overlay of the cycles of a measurement. `quantity_names` is the pair
    (x name, y name) of the quantities of the cycle and `labels` the pair
    (x label, y label) of the axes. Cycles that do not have both quantities are
    skipped.
    `names` optionally gives the trace names, one per cycle (same order as
    `cycles`), cycles without a name are called "<y_label> <index>".
    """
    x_name, y_name = quantity_names
    x_label, y_label = labels
    fig = go.Figure().update_layout(title_text=title)
    x_ref = y_ref = None
    for idx, cycle in enumerate(cycles or []):
        x = getattr(cycle, x_name, None)
        y = getattr(cycle, y_name, None)
        if x is None or y is None:
            continue
        if x_ref is None:
            x_ref, y_ref = x, y
        trace_name = f'{y_label} {idx}'
        if names is not None and idx < len(names) and names[idx]:
            trace_name = names[idx]
        fig.add_trace(
            go.Scatter(
                name=trace_name,
                x=x,
                y=y,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )
    if x_ref is None:
        return fig
    fig.update_layout(
        title_text=title,
        showlegend=True,
        xaxis={'fixedrange': False, 'title': _axis_title(x_label, _unit_str(x_ref))},
        yaxis={'fixedrange': False, 'title': _axis_title(y_label, _unit_str(y_ref))},
        hovermode='x unified',
    )
    return _side_legend(fig)


def make_xas_plot(title, x, x_label, y_list, y_label):
    fig = go.Figure().update_layout(
        title_text=title,
    )
    if x is None or y_list is None or len(y_list) < 1:
        return fig
    for idx, y in enumerate(y_list):
        fig.add_traces(
            go.Scatter(
                name=f'{y_label} {idx}' if len(y_list) > 1 else y_label,
                x=x,
                y=y,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )

    x_unit = getattr(x, 'units', None)
    x_unit_str = f'{x_unit:~P}' if x_unit else 'a.u.'
    y_unit = getattr(y_list[0], 'units', None)
    y_unit_str = f'{y_unit:~P}' if y_unit else 'a.u.'
    fig.update_layout(
        title_text=title,
        xaxis={
            'fixedrange': False,
            'title': f'{x_label} ({x_unit_str})',
        },
        yaxis={
            'fixedrange': False,
            'title': f'{y_label} ({y_unit_str})',
        },
        hovermode='x unified',
    )
    return _side_legend(fig)


def make_xy_plot(
    x,
    y,
    title,
    x_label,
    y_label,
    trace_name=None,
    hovermode='x unified',
):
    """Generic single trace line plot for any x/y quantity pair."""
    fig = go.Figure().update_layout(title_text=title)
    if x is None or y is None:
        return fig
    fig.add_trace(
        go.Scatter(
            name=trace_name or y_label,
            x=x,
            y=y,
            mode='lines',
            hoverinfo='x+y+name',
        )
    )
    fig.update_layout(
        title_text=title,
        xaxis={'fixedrange': False, 'title': _units_label(x_label, x)},
        yaxis={'fixedrange': False, 'title': _units_label(y_label, y)},
        hovermode=hovermode,
    )
    return fig


def make_oxygen_plot(time, oxygen):
    return make_xy_plot(time, oxygen, 'Oxygen over Time', 'Time', 'Oxygen')


def make_flow_rate_plot(time, flow_rate_measured, flow_rate_set):
    fig = go.Figure().update_layout(title_text='Flow Rate')
    if time is None:
        return fig
    for name, values in (
        ('Flow Rate Measured', flow_rate_measured),
        ('Flow Rate Set', flow_rate_set),
    ):
        if values is None:
            continue
        fig.add_trace(
            go.Scatter(
                name=name,
                x=time,
                y=values,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )
    fig.update_layout(
        title_text='Flow Rate',
        showlegend=True,
        xaxis={'fixedrange': False, 'title': _units_label('Time', time)},
        yaxis={
            'fixedrange': False,
            'title': _units_label('Flow Rate', flow_rate_measured),
        },
        hovermode='x unified',
    )
    return _side_legend(fig)


def make_raman_plot(raman_shift, intensity, peaks_raman=None, peaks_intensity=None):
    fig = go.Figure().update_layout(title_text='Raman Spectrum')
    if raman_shift is None or intensity is None:
        return fig
    fig.add_trace(
        go.Scatter(
            name='Intensity',
            x=raman_shift,
            y=intensity,
            mode='lines',
            line={'color': 'rgb(40, 80, 130)'},
            hoverinfo='x+y+name',
        )
    )
    if peaks_raman is not None and peaks_intensity is not None:
        fig.add_trace(
            go.Scatter(
                name='Peaks',
                x=peaks_raman,
                y=peaks_intensity,
                mode='markers',
                marker={'color': 'rgb(100, 0, 0)'},
                hoverinfo='x+y+name',
            )
        )
    fig.update_layout(
        title_text='Raman Spectrum',
        showlegend=True,
        xaxis={
            'fixedrange': False,
            'title': _units_label('Raman Shift', raman_shift),
        },
        yaxis={'fixedrange': False, 'title': _units_label('Intensity', intensity)},
        hovermode='x unified',
    )
    return _side_legend(fig)


def make_xrd_plot(traces):
    """
    XRD pattern(s). `traces` is a list of (name, angle, intensity) tuples,
    entries with missing data are skipped.
    """
    fig = go.Figure().update_layout(title_text='XRD')
    x_ref = None
    for name, angle, intensity in traces:
        if angle is None or intensity is None:
            continue
        if x_ref is None:
            x_ref = angle
        fig.add_trace(
            go.Scatter(
                name=name,
                x=angle,
                y=intensity,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )
    fig.update_layout(
        title_text='XRD',
        showlegend=True,
        xaxis={'fixedrange': False, 'title': _units_label('Angle', x_ref)},
        yaxis={'fixedrange': False, 'title': 'Counts'},
        hovermode='x unified',
    )
    return _side_legend(fig)


def make_xrd_data_plot(data):
    """XRD plot for a single `data` section with angle and intensity."""
    if data is None:
        return make_xrd_plot([])
    return make_xrd_plot([('XRD', data.angle, data.intensity)])


def make_xrd_measurements_plot(measurements, shifted_data=None):
    """XRD plot for the measurements (and optionally shifted data) of an XRD entry."""
    traces = []
    for idx, measurement in enumerate(measurements or []):
        traces.append(
            (
                f'Measurement {idx}',
                getattr(measurement, 'angle', None),
                getattr(measurement, 'intensity', None),
            )
        )
    for idx, measurement in enumerate(shifted_data or []):
        traces.append(
            (
                f'Shifted {idx}',
                getattr(measurement, 'angle', None),
                getattr(measurement, 'intensity', None),
            )
        )
    return make_xrd_plot(traces)


def make_xrd_library_plot(measurements):
    """Integrated XRD patterns (q vs. intensity) of all measurements of a library."""
    fig = go.Figure().update_layout(title_text='XRD Library')
    if not measurements:
        return fig
    for idx, measurement in enumerate(measurements):
        if measurement.q_nm_inv is None or measurement.intensity is None:
            continue
        fig.add_trace(
            go.Scatter(
                name=measurement.name or f'Measurement {idx}',
                x=measurement.q_nm_inv,
                y=measurement.intensity,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )
    fig.update_layout(
        title_text='XRD Library',
        showlegend=False,
        xaxis={'fixedrange': False, 'title': 'q (1/nm)'},
        yaxis={'fixedrange': False, 'title': 'Intensity'},
        hovermode='closest',
    )
    return fig
