from flask import Flask, render_template, request, Response
import plotly.graph_objects as go
import datetime
import xarray
import io
import csv
from geopy.geocoders import Nominatim
from geopy.exc import GeopyError

dataset = xarray.open_dataset('CERES_SYN1deg_200912-202601.nc', decode_times=True)

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    latitude = None
    longitude = None
    year = None
    x_data = []
    flux_year = []
    delta_year = []
    flux_mean = []
    flux_sd = []
    delta_mean = []
    delta_sd = []

    if request.method == 'POST':
        if request.form.get('latitude') and request.form.get('longitude'):
            try:
                latitude = float(request.form['latitude'])
                longitude = float(request.form['longitude'])
            except ValueError:
                return "Invalid coordinates. Please enter numeric values.", 400
        else:
            city = request.form.get('city')
            state = request.form.get('state')
            country = request.form.get('country')

            location_query = ", ".join(
                part for part in [city, state, country] if part
            )

            if not location_query:
                return "Please enter a location or coordinates.", 400

            geolocator = Nominatim(user_agent="solarU_app")

            try:
                location = geolocator.geocode(location_query, timeout=10)
            except GeopyError:
                return "Geocoding service unavailable. Please try again.", 503

            if location:
                latitude = location.latitude
                longitude = location.longitude
            else:
                return "Location not found. Please check the details and try again.", 400

        try:
            year = int(request.form.get('year') or 2025)
        except ValueError:
            return "Invalid year.", 400

        if not (-90 <= latitude <= 90):
            return "Latitude must be between -90 and 90.", 400

        if not (-180 <= longitude <= 360):
            return "Longitude must be between -180 and 360.", 400

        if not (2010 <= year <= 2025):
            return "Year must be between 2010 and 2025.", 400

        # Normalize longitude to the CERES 0-360 coordinate system.
        longitude = longitude % 360

        if latitude is not None and longitude is not None:

            # Select the nearest CERES grid cell
            # Circular distance handles the 0/360 longitude boundary
            lon_distance = abs((dataset.lon - longitude + 180) % 360 - 180)
            nearest_lon = float(
                dataset.lon.isel(lon=lon_distance.argmin()).values
            )

            ds_all = dataset.sel(
                lat=latitude,
                lon=nearest_lon,
                method='nearest'
            ).sel(
                time=slice(
                    datetime.datetime(2009, 12, 1),
                    datetime.datetime(2025, 12, 31)
                )
            )

            flux_all = (
                ds_all['adj_sfc_sw_direct_all_mon']
                + ds_all['adj_sfc_sw_diff_all_mon']
            )

            # Historical climatology: 2010-2025.
            flux_reference = flux_all.sel(
                time=slice(
                    datetime.datetime(2010, 1, 1),
                    datetime.datetime(2025, 12, 31)
                )
            )

            flux_clim_mean = flux_reference.groupby('time.month').mean(dim='time')
            flux_clim_sd = flux_reference.groupby('time.month').std(dim='time')

            # Differences before restricting to 2010-2025
            # January is compared with the previous December
            delta_all = flux_all.diff(dim='time')

            delta_reference = delta_all.sel(
                time=slice(
                    datetime.datetime(2010, 1, 1),
                    datetime.datetime(2025, 12, 31)
                )
            )

            delta_clim_mean = delta_reference.groupby('time.month').mean(dim='time')
            delta_clim_sd = delta_reference.groupby('time.month').std(dim='time')

            # Selected year including previous December
            flux_selected_full = flux_all.sel(
                time=slice(
                    datetime.datetime(year - 1, 12, 1),
                    datetime.datetime(year, 12, 31)
                )
            )

            flux_selected = flux_selected_full.sel(
                time=slice(
                    datetime.datetime(year, 1, 1),
                    datetime.datetime(year, 12, 31)
                )
            )

            delta_selected = flux_selected_full.diff(dim='time').sel(
                time=slice(
                    datetime.datetime(year, 1, 1),
                    datetime.datetime(year, 12, 31)
                )
            )

            x_data = [
                'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
            ]

            flux_year = flux_selected.values
            delta_year = delta_selected.values

            flux_mean = flux_clim_mean.values
            flux_sd = flux_clim_sd.values

            delta_mean = delta_clim_mean.values
            delta_sd = delta_clim_sd.values

    # CSV export
    if request.method == 'POST' and request.form.get('download') == 'csv':

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            'Latitude',
            'Longitude (0-360)',
            'Year',
            'Month',
            'Solar Insolation (W/m2)',
            'Historical Mean 2010-2025 (W/m2)',
            'Historical SD (W/m2)',
            'Monthly Change (W/m2)',
            'Historical Monthly Change Mean (W/m2)',
            'Historical Monthly Change SD (W/m2)'
        ])

        for i, month in enumerate(x_data):
            writer.writerow([
                latitude,
                longitude,
                year,
                month,
                float(flux_year[i]),
                float(flux_mean[i]),
                float(flux_sd[i]),
                float(delta_year[i]),
                float(delta_mean[i]),
                float(delta_sd[i])
            ])

        filename = f"SolarU_{year}_{latitude:.2f}_{longitude:.2f}.csv"

        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"'
            }
        )

    fig = go.Figure()

    if len(x_data) > 0:
        month_z = x_data

        flux_upper = flux_mean + flux_sd
        flux_lower = flux_mean - flux_sd

        delta_upper = delta_mean + delta_sd
        delta_lower = delta_mean - delta_sd

        fig.add_trace(go.Scatter(
            x=x_data,
            y=flux_upper,
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))

        fig.add_trace(go.Scatter(
            x=x_data,
            y=flux_lower,
            mode='lines',
            fill='tonexty',
            line=dict(width=0),
            fillcolor='rgba(0, 0, 255, 0.15)',
            name='absolute 2010–2025 ± SD',
            hoverinfo='skip'
        ))

        fig.add_trace(go.Scatter(
            x=x_data,
            y=flux_year,
            name=f'absolute {year}',
            line_color="#0000ff",
            hovertemplate='%{x}<br>absolute: %{y:.1f} W/m<sup>2</sup><extra></extra>'
        ))

        fig.add_trace(go.Scatter(
            x=month_z,
            y=delta_upper,
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))

        fig.add_trace(go.Scatter(
            x=month_z,
            y=delta_lower,
            mode='lines',
            fill='tonexty',
            line=dict(width=0),
            fillcolor='rgba(255, 128, 0, 0.15)',
            name='monthly change 2010–2025 ± SD',
            hoverinfo='skip'
        ))

        fig.add_trace(go.Scatter(
            x=month_z,
            y=delta_year,
            name=f'monthly change {year}',
            line_color="#ff8000",
            hovertemplate='%{x}<br>monthly change: %{y:.1f} W/m<sup>2</sup><extra></extra>'
        ))

    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="right",
            x=1
        ),
        margin=dict(l=50, r=20, b=50, t=65, pad=10),
        yaxis_title="Solar Insolation (W/m<sup>2</sup>)"
    )

    div = fig.to_html(full_html=False)

    return render_template(
        'index.html',
        chart_div=div,
        latitude=latitude,
        longitude=longitude,
        year=year
    )

if __name__ == '__main__':
    app.run(debug=True)

