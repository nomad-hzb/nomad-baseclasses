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
from nomad.datamodel.data import ArchiveSection
from nomad.datamodel.metainfo.plot import PlotlyFigure, PlotSection
from nomad.metainfo import MEnum, Quantity, Section, SubSection

from baseclasses.helper.plotly_plots import make_multi_quantity_plot
from baseclasses.helper.potentiostat_plotly_plots import (
    make_bode_plot,
    make_nyquist_plot,
)

from .potentiostat_measurement import PotentiostatMeasurement, PotentiostatProperties


def make_eis_time_figures(section):
    """
    One figure per quantity of an impedance measurement, plotted over the time.
    `section` holds the time, frequency, z_real, z_imaginary, z_modulus and z_angle.
    """
    groups = [
        ('Frequency', {'Frequency': section.frequency}),
        ('Z Real', {'Z real': section.z_real}),
        ('Z Imaginary', {'Z imaginary': section.z_imaginary}),
        ('Z Modulus', {'Z modulus': section.z_modulus}),
        ('Z Angle', {'Z angle': section.z_angle}),
    ]
    figures = []
    for label, quantities in groups:
        fig = make_multi_quantity_plot(label, section.time, 'Time', quantities)
        if fig.data:
            figures.append(PlotlyFigure(label=label, figure=json.loads(fig.to_json())))
    return figures


class EISProperties(PotentiostatProperties):
    dc_voltage = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007219'],
        type=np.dtype(np.float64),
        unit=('V'),
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='V'),
    )

    dc_voltage_measured_against = Quantity(
        type=MEnum('Eoc', 'Eref'),
        shape=[],
        a_eln=dict(
            component='EnumEditQuantity',
        ),
    )

    initial_frequency = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007241'],
        type=np.dtype(np.float64),
        unit=('Hz'),
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='Hz'),
    )

    final_frequency = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007242'],
        type=np.dtype(np.float64),
        unit=('Hz'),
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='Hz'),
    )

    points_per_decade = Quantity(
        type=np.dtype(np.float64), a_eln=dict(component='NumberEditQuantity')
    )

    ac_voltage = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007219'],
        type=np.dtype(np.float64),
        unit=('mV'),
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='mV'),
    )


class EISResults(ArchiveSection):
    uncompensated_resistance = Quantity(
        type=np.dtype(np.float64),
        unit=('ohm'),
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='ohm'),
    )


class EISCycle(PlotSection, ArchiveSection):
    time = Quantity(type=np.dtype(np.float64), shape=['n_values'], unit='s')

    frequency = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007239'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='Hz',
    )

    z_real = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='ohm',
    )

    z_imaginary = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='ohm',
    )

    z_modulus = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='ohm',
    )

    z_angle = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='degree',
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        self.figures = make_eis_time_figures(self)


class EISPropertiesWithData(PlotSection, EISProperties):
    m_def = Section(label_quantity='name')

    data = SubSection(section_def=EISCycle)

    results = SubSection(section_def=EISResults)


class ElectrochemicalImpedanceSpectroscopy(PotentiostatMeasurement, PlotSection):
    m_def = Section(links=['https://w3id.org/nfdi4cat/voc4cat_0007209'])

    metadata_file = Quantity(
        type=str,
        a_eln=dict(component='FileEditQuantity'),
        a_browser=dict(adaptor='RawFileAdaptor'),
    )

    time = Quantity(type=np.dtype(np.float64), shape=['n_values'], unit='s')

    frequency = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007239'],
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='Hz',
    )

    z_real = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='ohm',
    )

    z_imaginary = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='ohm',
    )

    z_modulus = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='ohm',
    )

    z_angle = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='degree',
    )

    properties = SubSection(section_def=EISProperties)

    results = SubSection(section_def=EISResults)

    def derive_n_values(self):
        if self.time or self.frequency:
            return max(len(self.time), len(self.frequency))
        return 0

    n_values = Quantity(type=int, derived=derive_n_values)

    def normalize(self, archive, logger):
        self.method = 'Electrochemical Impedance Spectroscopy'
        super().normalize(archive, logger)
        self.figures = make_eis_time_figures(self)
        nyquist = make_nyquist_plot(z_real=self.z_real, z_imaginary=self.z_imaginary)
        bode = make_bode_plot(
            frequency=self.frequency,
            z_modulus=self.z_modulus,
            z_angle=self.z_angle,
        )
        self.figures.append(
            PlotlyFigure(label='Nyquist Plot', figure=json.loads(nyquist.to_json()))
        )
        self.figures.append(
            PlotlyFigure(label='Bode Plot', figure=json.loads(bode.to_json()))
        )


class ElectrochemicalImpedanceSpectroscopyMultiple(
    PotentiostatMeasurement, PlotSection
):
    m_def = Section(links=['https://w3id.org/nfdi4cat/voc4cat_0007209'])

    measurements = SubSection(section_def=EISPropertiesWithData, repeats=True)

    def normalize(self, archive, logger):
        super().normalize(archive, logger)
        self.method = 'Multiple Electrochemical Impedance Spectroscopy'
        self.figures = []
        nyquist = make_nyquist_plot(self.measurements)
        bode = make_bode_plot(self.measurements)
        self.figures.append(
            PlotlyFigure(label='Nyquist Plot', figure=json.loads(nyquist.to_json()))
        )
        self.figures.append(
            PlotlyFigure(label='Bode Plot', figure=json.loads(bode.to_json()))
        )
        for measurement in self.measurements:
            measurement.data.normalize(archive, logger)
