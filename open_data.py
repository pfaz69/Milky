import h5py



def open_stream_orbit(
    file_name:str='./data_sample/stream_orbit_pal5_monte_carlo_009_sample.hdf5'):
    with h5py.File(file_name, 'r') as f:
        xs=f['xs'][:]
        ys=f['ys'][:]
        zs=f['zs'][:]
        vxs=f['vxs'][:]
        vys=f['vys'][:]
        vzs=f['vzs'][:]
        ts=f['time_stamps'][:]
        return ts, xs, ys, zs, vxs, vys, vzs,

def open_perturber_orbit(
    file_name:str='./data_sample/perturber_orbit_NGC104_monte_carlo_009_orbit_sample.hdf5'):
    with h5py.File(file_name, 'r') as f:
        xp=f['xp'][:]
        yp=f['yp'][:]
        zp=f['zp'][:]
        vxp=f['vxp'][:]
        vyp=f['vyp'][:]
        vzp=f['vzp'][:]
        tp=f['tp'][:]
        return tp, xp, yp, zp, vxp, vyp, vzp
