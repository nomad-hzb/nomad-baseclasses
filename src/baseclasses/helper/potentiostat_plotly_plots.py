import plotly.graph_objects as go

from .plotly_plots import _axis_title, _side_legend, _unit_str, _units_label


def make_current_over_voltage_plot(current, voltage):
    if current is None or voltage is None:
        return go.Figure().update_layout(
            title_text='Current over Voltage',
        )
    fig = go.Figure(
        data=[
            go.Scatter(
                name='Current',
                x=voltage,
                y=current,
                mode='lines',
                hoverinfo='x+y+name',
            )
        ]
    )
    fig.update_layout(
        title_text='Current over Voltage',
        showlegend=True,
        xaxis={
            'fixedrange': False,
            'title': f'Voltage ({voltage.units:~P})',
        },
        yaxis={
            'fixedrange': False,
            'title': f'Current ({current.units:~P})',
        },
        hovermode='x unified',
    )
    return fig


def make_current_density_over_voltage_rhe_plot(
    current_density, voltage_rhe_compensated
):
    if current_density is None or voltage_rhe_compensated is None:
        return go.Figure().update_layout(
            title_text='Current Density over Voltage RHE',
        )
    fig = go.Figure(
        data=[
            go.Scatter(
                name='Current Density',
                x=voltage_rhe_compensated,
                y=current_density,
                mode='lines',
                hoverinfo='x+y+name',
            )
        ]
    )
    fig.update_layout(
        title_text='Current Density over Voltage RHE',
        showlegend=True,
        xaxis={
            'fixedrange': False,
            'title': f'Voltage RHE compensated ({voltage_rhe_compensated.units:~P})',
        },
        yaxis={
            'fixedrange': False,
            'title': f'Current Density ({current_density.units:~P})',
        },
        hovermode='x unified',
    )
    return fig


def make_charge_current_density_plot(time, current_density, charge_density):
    """Current density (left axis) and charge density (right axis) over time."""
    fig = go.Figure().update_layout(title_text='Charge and Current Density')
    if time is None or current_density is None or charge_density is None:
        return fig
    fig.add_trace(
        go.Scatter(
            name='Current Density',
            x=time,
            y=current_density,
            mode='lines',
            hoverinfo='x+y+name',
            yaxis='y1',
        )
    )
    fig.add_trace(
        go.Scatter(
            name='Charge Density',
            x=time,
            y=charge_density,
            mode='lines',
            hoverinfo='x+y+name',
            yaxis='y2',
        )
    )
    fig.update_layout(
        title_text='Charge and Current Density',
        showlegend=True,
        xaxis={'fixedrange': False, 'title': _units_label('Time', time)},
        yaxis={
            'fixedrange': False,
            'title': _units_label('Current Density', current_density),
        },
        yaxis2={
            'fixedrange': False,
            'title': _units_label('Charge Density', charge_density),
            'overlaying': 'y',
            'side': 'right',
        },
        hovermode='x unified',
    )
    return _side_legend(fig, x=1.12)


def make_bode_plot(
    measurements=None,
    *,
    frequency=None,
    z_modulus=None,
    z_angle=None,
    title='Bode Plot',
):
    """
    Bode plot of one or more impedance spectra: |Z| (left y axis) and the phase
    angle (right y axis) over the frequency on a logarithmic axis.

    Either pass `measurements`, a list of cycles with `cycle.data.frequency`,
    `.z_modulus` and `.z_angle`, or pass the quantities `frequency`, `z_modulus`
    and `z_angle` directly (e.g. for entries that hold the data on the top level).

    Traces without data are left out. Without any modulus, the phase angle uses
    the left y axis. Empty figure if there is nothing to plot.
    """
    fig = go.Figure().update_layout(title_text=title)
    if measurements:
        datasets = [
            (
                f' {idx}',
                cycle.data.frequency,
                cycle.data.z_modulus,
                cycle.data.z_angle,
            )
            for idx, cycle in enumerate(measurements)
            if cycle.data is not None
        ]
    else:
        datasets = [('', frequency, z_modulus, z_angle)]
    datasets = [
        (suffix, freq, modulus, angle)
        for suffix, freq, modulus, angle in datasets
        if freq is not None and (modulus is not None or angle is not None)
    ]
    if not datasets:
        return fig

    has_modulus = any(modulus is not None for _, _, modulus, _ in datasets)
    modulus_ref = angle_ref = None
    for suffix, freq, modulus, angle in datasets:
        if modulus is not None:
            modulus_ref = modulus if modulus_ref is None else modulus_ref
            fig.add_trace(
                go.Scatter(
                    name=f'|Z|{suffix}',
                    x=freq,
                    y=modulus,
                    mode='lines',
                    hoverinfo='x+y+name',
                    yaxis='y1',
                )
            )
        if angle is not None:
            angle_ref = angle if angle_ref is None else angle_ref
            fig.add_trace(
                go.Scatter(
                    name=f'Phase(Z){suffix}',
                    x=freq,
                    y=angle,
                    mode='lines',
                    hoverinfo='x+y+name',
                    yaxis='y2' if has_modulus else 'y1',
                )
            )

    layout = {
        'title_text': title,
        'xaxis': {
            'fixedrange': False,
            'type': 'log',
            'title': _units_label('Frequency', datasets[0][1]),
        },
        'hovermode': 'closest',
    }
    if has_modulus:
        layout['yaxis'] = {
            'fixedrange': False,
            'title': _units_label('|Z|', modulus_ref),
        }
        if angle_ref is not None:
            layout['yaxis2'] = {
                'fixedrange': False,
                'title': _units_label('Phase', angle_ref),
                'overlaying': 'y',
                'side': 'right',
            }
    else:
        layout['yaxis'] = {
            'fixedrange': False,
            'title': _units_label('Phase', angle_ref),
        }
    fig.update_layout(**layout)
    return _side_legend(fig, x=1.12)


def make_nyquist_plot(
    measurements=None, *, z_real=None, z_imaginary=None, title='Nyquist Plot'
):
    """
    Nyquist plot (Re(Z) over -Im(Z)) of one or more impedance spectra.

    Either pass `measurements`, a list of cycles with `cycle.data.z_real` and
    `.z_imaginary` (one trace per cycle), or pass the quantities `z_real` and
    `z_imaginary` directly (a single trace, e.g. for entries that hold the data
    on the top level).

    `z_imaginary` is plotted as given, the data is expected to hold -Im(Z).
    Cycles without data are left out. The axes use the unit of the data, or Ω if
    it has none.
    """
    fig = go.Figure().update_layout(title_text=title)
    if measurements:
        datasets = [
            (f'Nyquist {idx}', cycle.data.z_real, cycle.data.z_imaginary)
            for idx, cycle in enumerate(measurements)
            if cycle.data is not None
        ]
    else:
        datasets = [('Nyquist', z_real, z_imaginary)]
    datasets = [
        (name, real, imaginary)
        for name, real, imaginary in datasets
        if real is not None and imaginary is not None
    ]
    if not datasets:
        return fig
    for name, real, imaginary in datasets:
        fig.add_trace(
            go.Scatter(
                name=name,
                x=real,
                y=imaginary,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )
    _, real, imaginary = datasets[0]
    fig.update_layout(
        title_text=title,
        xaxis={
            'fixedrange': False,
            'title': _axis_title('Re(Z)', _unit_str(real) or 'Ω'),
        },
        yaxis={
            'fixedrange': False,
            'title': _axis_title('-Im(Z)', _unit_str(imaginary) or 'Ω'),
        },
        hovermode='closest',
    )
    return _side_legend(fig)
