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

import numpy as np
import pandas as pd
from nomad.datamodel.data import ArchiveSection
from nomad.datamodel.metainfo.basesections import (
    CompositeSystemReference,
)
from nomad.datamodel.metainfo.plot import PlotlyFigure, PlotSection
from nomad.metainfo import Quantity, Section, SubSection

from baseclasses import BaseMeasurement
from baseclasses.helper.plotly_plots import make_cycles_plot, make_multi_quantity_plot


def _make_figures(x, groups):
    """
    One PlotlyFigure per group of quantities, plotted over `x`. `groups` is a list of
    (label, {name: quantity}), groups without data are left out.
    """
    figures = []
    for label, quantities in groups:
        fig = make_multi_quantity_plot(label, x, 'Time', quantities)
        if fig.data:
            figures.append(PlotlyFigure(label=label, figure=json.loads(fig.to_json())))
    return figures


class ProcessedEfficiency(PlotSection, ArchiveSection):
    m_def = Section(label_quantity='name')

    name = Quantity(type=str, a_eln=dict(component='StringEditQuantity'))

    time = Quantity(
        type=np.dtype(np.float64),
        description='Time array of the MPP tracking measurement',
        shape=['*'],
        unit='hour',
    )

    efficiency = Quantity(
        type=np.dtype(np.float64),
        description='Efficiency array of the MPP tracking measurement',
        shape=['*'],
    )

    def plot_groups(self):
        """
        Groups of quantities that are plotted together over the time, as list of
        (label, {name: quantity}). Subclasses extend this with their own quantities.
        """
        return [('PCE', {'PCE': self.efficiency})]

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        self.figures = _make_figures(self.time, self.plot_groups())


class JVData(ProcessedEfficiency):
    v_oc = Quantity(type=np.dtype(np.float64), shape=['*'], unit='V')

    j_sc = Quantity(type=np.dtype(np.float64), shape=['*'], unit='mA/cm^2')

    fill_factor = Quantity(type=np.dtype(np.float64), shape=['*'])


class PixelData(ProcessedEfficiency):
    include_for_average = Quantity(
        type=bool, default=True, a_eln=dict(component='BoolEditQuantity')
    )

    best_pixel = Quantity(
        type=bool, default=False, a_eln=dict(component='BoolEditQuantity')
    )

    voltage = Quantity(
        type=np.dtype(np.float64),
        description='Voltage array of the MPP tracking measurement',
        shape=['*'],
        unit='V',
    )

    current_density = Quantity(
        type=np.dtype(np.float64),
        description='Current density array of the MPP tracking measurement',
        shape=['*'],
        unit='mA/cm^2',
    )

    jv_data = SubSection(section_def=JVData, repeats=True)

    def plot_groups(self):
        return super().plot_groups() + [
            ('Voltage', {'Voltage': self.voltage}),
            ('Current Density', {'Current density': self.current_density}),
        ]


class SampleData(PlotSection, CompositeSystemReference):
    m_def = Section(label_quantity='name')

    # name = Quantity(
    #     type=str,
    #     a_eln=dict(component='StringEditQuantity')
    # )

    parameter = Quantity(type=str, a_eln=dict(component='StringEditQuantity'))

    # samples = Quantity(
    #     type=Reference(CompositeSystem.m_def),
    #     shape=['*'],
    #     a_eln=dict(component='ReferenceEditQuantity'))

    time = Quantity(
        type=np.dtype(np.float64),
        description='Time array of the MPP tracking measurement',
        shape=['*'],
        unit='hour',
    )

    temperature = Quantity(
        type=np.dtype(np.float64),
        description='Temperature of sample during measurement',
        shape=['*'],
        unit='°C',
    )

    radiation = Quantity(
        type=np.dtype(np.float64),
        description='Radiation of sample during measurement',
        shape=['*'],
    )

    pixels = SubSection(section_def=PixelData, repeats=True)

    def make_figures(self):
        pixels = list(self.pixels or [])
        jv_data = [jv for pixel in pixels for jv in (pixel.jv_data or [])]
        pixel_names = [pixel.name for pixel in pixels]
        jv_names = [
            f'{pixel.name} {jv.name}'
            for pixel in pixels
            for jv in (pixel.jv_data or [])
        ]
        # (label, sections that are overlaid, trace names, y quantity, y label)
        overlays = [
            ('Efficiency of Pixels', pixels, pixel_names, 'efficiency', 'PCE'),
            ('JV Data Efficiency', jv_data, jv_names, 'efficiency', 'PCE'),
            ('JV Data J sc', jv_data, jv_names, 'j_sc', 'J sc'),
            ('JV Data V oc', jv_data, jv_names, 'v_oc', 'V oc'),
            ('JV Data Fill Factor', jv_data, jv_names, 'fill_factor', 'Fill factor'),
        ]
        figures = []
        for label, sections, names, y_name, y_label in overlays:
            fig = make_cycles_plot(
                sections, ('time', y_name), label, ('Time', y_label), names=names
            )
            if fig.data:
                figures.append(
                    PlotlyFigure(label=label, figure=json.loads(fig.to_json()))
                )
        return figures + _make_figures(
            self.time,
            [
                ('Temperature', {'Temperature': self.temperature}),
                ('Radiation', {'Radiation': self.radiation}),
            ],
        )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        self.figures = self.make_figures()


class MPPTrackingHsprintCustom(BaseMeasurement):
    """
    MPP tracking measurement
    """

    m_def = Section(label_quantity='data_file', validate=False)

    data_file = Quantity(
        type=str,
        a_eln=dict(component='FileEditQuantity'),
        a_browser=dict(adaptor='RawFileAdaptor'),
    )

    load_data_from_file = Quantity(
        type=bool, default=True, a_eln=dict(component='BoolEditQuantity')
    )

    averaging_grouping_minutes = Quantity(
        type=np.dtype(np.int64), default=15, a_eln=dict(component='NumberEditQuantity')
    )

    pixel_area = Quantity(
        type=np.dtype(np.float64),
        unit='cm**2',
        default=0.18,
        shape=[],
        a_eln=dict(component='NumberEditQuantity'),
    )

    samples = SubSection(section_def=SampleData, repeats=True)

    averages = SubSection(section_def=ProcessedEfficiency, repeats=True)

    best_pixels = SubSection(section_def=ProcessedEfficiency, repeats=True)

    def normalize(self, archive, logger):
        self.method = 'MPP Tracking'
        super().normalize(archive, logger)

        # calculate averages and best pixels
        best_pixels = []
        averages = {}
        for i, sample in enumerate(self.samples):
            for pixel in sample.pixels:
                if pixel.best_pixel:
                    pixel_entry = ProcessedEfficiency(
                        name=f'{sample.name} {pixel.name}',
                        time=pixel.time,
                        efficiency=pixel.efficiency,
                    )
                    best_pixels.append(pixel_entry)

            if sample.parameter is None:
                continue
            parameter = sample.parameter
            for j, pixel in enumerate(sample.pixels):
                if pixel.include_for_average:
                    df = pd.DataFrame()
                    df['time'] = pixel.time
                    df[f'efficiency_{i}_{j}'] = pixel.efficiency
                    df.dropna(inplace=True)
                    df.set_index('time')
                    if parameter in averages:
                        averages[parameter] = pd.merge_asof(
                            averages[parameter], df, on='time', direction='nearest'
                        )
                    else:
                        averages.update({parameter: df})

        self.best_pixels = best_pixels

        avgs = []
        for parameter, avg_data in averages.items():
            avg_data['eff_mean'] = avg_data[
                [c for c in avg_data.columns if c != 'time']
            ].mean(axis=1)

            avg = ProcessedEfficiency(
                name=parameter, time=avg_data.time, efficiency=avg_data.eff_mean
            )
            avgs.append(avg)
        self.averages = avgs
