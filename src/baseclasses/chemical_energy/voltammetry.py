#
# Copyright The NOMAD Authors.
#
# This file is part of NOMAD. See https://nomad-lab.eu for further info.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

import json
import os

import numpy as np
import pandas as pd
from nomad.datamodel.metainfo.plot import PlotlyFigure, PlotSection
from nomad.metainfo import Quantity, Section, SubSection

from baseclasses.helper.plotly_plots import (
    make_cycles_plot,
    make_multi_quantity_plot,
    make_plots_by_unit,
)
from baseclasses.helper.potentiostat_plotly_plots import (
    make_current_density_over_voltage_rhe_plot,
    make_current_over_voltage_plot,
)

from .potentiostat_measurement import (
    PotentiostatMeasurement,
    PotentiostatProperties,
    VoltammetryCycle,
)

# encoding = "iso-8859-1"


# def headeranddelimiter(file):
#     header = 0
#     header_found = False
#     decimal = "."
#     with open(file, "br") as f:
#         for i, line in enumerate(f):
#             line = line.decode(encoding)
#             if line.startswith("mode"):
#                 header = i
#                 header_found = True
#             if header_found:
#                 if "," in line and "." not in line:
#                     decimal = ","
#                 if "." in line and decimal == ",":
#                     raise Exception("decimal delimiter . and , found")

#     return header, decimal


class VoltammetryCycleWithPlot(VoltammetryCycle, PlotSection):
    """
    Cycle of a voltammetry measurement. The cycles are plotted together (one trace
    per cycle) by `Voltammetry.make_figures`.
    """

    def plot_groups(self):
        """
        Groups of quantities that are plotted together over the time, as list of
        (label, {name: quantity}).
        """
        return [
            ('Current', {'Current': self.current}),
            (
                'Voltage',
                {
                    'Voltage': self.voltage,
                    'Voltage RHE uncompensated': self.voltage_rhe_uncompensated,
                    'Voltage ref compensated': self.voltage_ref_compensated,
                    'Voltage RHE compensated': self.voltage_rhe_compensated,
                },
            ),
            ('Control', {'Control': self.control}),
            ('Charge', {'Charge': self.charge}),
            ('Current Density', {'Current density': self.current_density}),
        ]

    def make_figures(self):
        figures = []
        for label, quantities in self.plot_groups():
            fig = make_multi_quantity_plot(label, self.time, 'Time', quantities)
            if fig.data:
                figures.append(
                    PlotlyFigure(label=label, figure=json.loads(fig.to_json()))
                )
        return figures

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        self.figures = self.make_figures()


class Voltammetry(PotentiostatMeasurement, PlotSection):
    m_def = Section(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007237'],
    )

    metadata_file = Quantity(
        type=str,
        a_eln=dict(component='FileEditQuantity'),
        a_browser=dict(adaptor='RawFileAdaptor'),
    )

    voltage_shift = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007219'],
        type=np.dtype(np.float64),
        default=0,
        unit=('V'),
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='V'),
    )

    resistance = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007222'],
        type=np.dtype(np.float64),
        default=0,
        unit=('ohm'),
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='ohm'),
    )

    time = Quantity(type=np.dtype(np.float64), shape=['n_values'], unit='s')

    current = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007220'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='mA',
    )

    voltage = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007219'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='V',
    )

    control = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='V',
    )

    charge = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007252'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='mC',
    )

    current_density = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007221'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='mA/cm^2',
    )

    charge_density = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007253'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='mC/cm^2',
    )

    voltage_rhe_uncompensated = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007219'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='V',
    )

    voltage_ref_compensated = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007219'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='V',
    )

    voltage_rhe_compensated = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007219'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='V',
    )

    cycles = SubSection(section_def=VoltammetryCycleWithPlot, repeats=True)

    export_data_to_csv = Quantity(
        type=bool, default=False, a_eln=dict(component='BoolEditQuantity')
    )

    export_file = Quantity(
        type=str,
        a_eln=dict(component='FileEditQuantity'),
        a_browser=dict(adaptor='RawFileAdaptor'),
    )

    def export_cycle(self, archive, name):
        cycles = [self]
        if getattr(self, 'cycles'):
            cycles = self.cycles
        self.export_data_to_csv = False
        df_list = []
        for idx, cycle in enumerate(cycles):
            df = pd.DataFrame()
            if cycle.time is not None:
                df['time'] = cycle.time
            if cycle.current is not None:
                df['current'] = cycle.current
            if cycle.voltage is not None:
                df['voltage'] = cycle.voltage
            if cycle.control is not None:
                df['control'] = cycle.control
            if cycle.charge is not None:
                df['charge'] = cycle.charge
            if cycle.current_density is not None:
                df['current_density'] = cycle.current_density
            if getattr(cycle, 'charge_density', None) is not None:
                df['charge_density'] = cycle.charge_density
            if cycle.voltage_rhe_uncompensated is not None:
                df['voltage_rhe_uncompensated'] = cycle.voltage_rhe_uncompensated
            if cycle.voltage_ref_compensated is not None:
                df['voltage_ref_compensated'] = cycle.voltage_ref_compensated
            if cycle.voltage_rhe_compensated is not None:
                df['voltage_rhe_compensated'] = cycle.voltage_rhe_compensated
            df_list.append(df)

        df_final = pd.concat(df_list, keys=[idx for idx in range(len(cycles))])
        name = name.replace('#', '')
        export_name = f'{name}.csv'
        with archive.m_context.raw_file(export_name, 'w') as outfile:
            df_final.to_csv(outfile.name)
        self.export_file = export_name

    def derive_n_values(self):
        if self.current or self.voltage:
            return max(len(self.current), len(self.voltage))
        return 0

    n_values = Quantity(type=int, derived=derive_n_values)

    def make_figures(self):
        """
        Quantities with the same unit are plotted over time in the same graph, every
        other unit gets its own graph over time.
        """
        figures = []
        quantities = {
            'Current': self.current,
            'Voltage': self.voltage,
            'Control': self.control,
            'Charge': self.charge,
            'Current Density': self.current_density,
            'Charge Density': self.charge_density,
            'Voltage RHE uncompensated': self.voltage_rhe_uncompensated,
            'Voltage ref compensated': self.voltage_ref_compensated,
            'Voltage RHE compensated': self.voltage_rhe_compensated,
        }
        for label, fig in make_plots_by_unit(
            self.time, 'Time', quantities, titles={'V': 'Voltage'}
        ):
            figures.append(PlotlyFigure(label=label, figure=json.loads(fig.to_json())))
        return figures

    def make_plots_over_voltage(self):
        figures = []
        if self.cycles:
            for label, fig in (
                (
                    'Current Density over Voltage RHE',
                    make_cycles_plot(
                        self.cycles,
                        ('voltage_rhe_compensated', 'current_density'),
                        'Current Density over Voltage RHE',
                        ('Voltage RHE compensated', 'Current Density'),
                    ),
                ),
                (
                    'Current over Voltage',
                    make_cycles_plot(
                        self.cycles,
                        ('voltage', 'current'),
                        'Current over Voltage',
                        ('Voltage', 'Current'),
                    ),
                ),
            ):
                if fig.data:
                    figures.append(
                        PlotlyFigure(label=label, figure=json.loads(fig.to_json()))
                    )
        else:
            for label, fig in (
                (
                    'Current Density over Voltage RHE',
                    make_current_density_over_voltage_rhe_plot(
                        self.current_density, self.voltage_rhe_compensated
                    ),
                ),
                (
                    'Current over Voltage',
                    make_current_over_voltage_plot(self.current, self.voltage),
                ),
            ):
                if fig.data:
                    figures.append(
                        PlotlyFigure(label=label, figure=json.loads(fig.to_json()))
                    )
        return figures

    def normalize(self, archive, logger):
        super().normalize(archive, logger)

        # if self.metadata_file:
        #     try:
        #         with archive.m_context.raw_file(self.metadata_file) as f:
        #             if os.path.splitext(self.data_file)[-1] == ".mps":
        #                 from ..helper.mps_file_parser import read_mps_file
        #                 self.metadata = read_mps_file(f.name)

        #     except Exception as e:
        #         logger.error(e)

        if self.cycles is not None:
            for i, cycle in enumerate(self.cycles):
                name = f'{os.path.splitext(self.data_file)[0]}_cycle_{i}'
                cycle.export_cycle(archive, name)

        if self.export_data_to_csv:
            self.export_cycle(archive, os.path.splitext(self.data_file)[0] + '_data')

        if self.resistance is not None and self.voltage_shift is not None:
            resistance = np.array(self.resistance)
            shift = np.array(self.voltage_shift)
            if self.voltage is not None and self.current is not None:
                volts = np.array(self.voltage)
                current = np.array(self.current) / 1000
                self.voltage_rhe_compensated = (volts + shift) - (current * resistance)
                self.voltage_ref_compensated = (volts) - (current * resistance)
                self.voltage_rhe_uncompensated = volts + shift

            if self.cycles is not None:
                for cycle in self.cycles:
                    if cycle.voltage is not None and cycle.current is not None:
                        volts = np.array(cycle.voltage)
                        current = np.array(cycle.current) / 1000
                        cycle.voltage_rhe_compensated = (volts + shift) - (
                            current * resistance
                        )
                        cycle.voltage_ref_compensated = (volts) - (current * resistance)
                        cycle.voltage_rhe_uncompensated = volts + shift

            area = None
            try:
                if self.properties is not None and getattr(
                    self.properties, 'sample_area', False
                ):
                    area = self.properties.sample_area
            except Exception:
                pass
            if (
                self.samples
                and len(self.samples) == 1
                and self.samples[0]['reference']
                and getattr(self.samples[0]['reference'], 'active_area', None)
            ):
                area = self.samples[0]['reference'].active_area
                if self.properties is None:
                    self.properties = PotentiostatProperties()
                self.properties.sample_area = area

            if self.properties is not None and area is not None:
                if self.current is not None:
                    self.current_density = self.current / area
                if self.charge is not None:
                    self.charge_density = self.charge / area

                if self.cycles is not None:
                    for cycle in self.cycles:
                        if cycle.current is not None:
                            cycle.current_density = cycle.current / area
                        cycle.normalize(archive, logger)

        self.figures = self.make_figures()
        if self.method in [
            'Linear Sweep Voltammetry',
            'Galvano dynamic sweep',
            'Cyclic Voltammetry',
        ]:
            self.figures.extend(self.make_plots_over_voltage())
