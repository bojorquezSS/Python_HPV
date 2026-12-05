"""Lee referencias existentes; no recalcula entradas, modelos ni trayectorias."""
import ast
import hashlib
import json
import re
from pathlib import Path
import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
OLD = ROOT/'docs/population_audit_2026-11-02'
MAT = ROOT.parent/'Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m'

# Descompone balances guardados y verifica fuentes sin alterar sus valores.
def main():
    if (OUT/'summary.json').exists():
        raise FileExistsError('Los resultados existentes no se sobrescriben.')
    protected = list((ROOT/'src').rglob('*.py'))+list(OLD.glob('*'))+[MAT]
    hashes = {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.is_file()}
    source = (ROOT/'src/hpv/parameters/demography.py').read_text(encoding='utf-8')
    tree = ast.parse(source)
    counts = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                  and any(isinstance(t,ast.Name) and t.id=='_INPUT_COUNTS' for t in n.targets))
    matlab = MAT.read_text(encoding='utf-8')
    comparison = {}
    for key,values in counts.items():
        block = re.search(r'pob\.'+key+r'\s*=\s*\[([^\]]+)\]',matlab).group(1)
        clean = re.sub(r'%[^\n]*','',block)
        numbers = np.array([int(x) for x in re.findall(r'\d+',clean)])
        comparison[key] = bool(np.array_equal(values,numbers))
    assert all(comparison.values())
    mat = loadmat(ROOT/'tests/fixtures/demography/BD_Rev_2016a2040.mat',simplify_cells=True)
    f,m = mat['pf'],mat['pm']; years = np.arange(2016,2041)
    annual = np.column_stack([years]+[np.asarray(f[k]) for k in ('Af','Of','mf','mfAs','df','d')]
                            +[np.asarray(m[k]) for k in ('Am','Om','mm','dm')]
                            +[np.full(25,f[k]) for k in ('mC','mCAs','muC')]
                            +[np.asarray(counts[k]) for k in ('Nf_datos','Nm_datos','Nf_15mas')])
    np.savetxt(OUT/'annual_parameters.csv',annual,delimiter=',',
        header='year,Af,Of,mf,mfAs,df,d,Am,Om,mm,dm,mC,mCAs,muC,Nf_data,Nm_data,Nf_15plus',comments='')
    summary = {'raw_counts_equal_matlab':comparison,'scenarios':[]}
    tables = []
    for name in ('TR4_case_0','TR6_case_0','TR8_case_0','TR8_case_4'):
        x = np.genfromtxt(OLD/(name+'.csv'),delimiter=',',names=True)
        time=x['year']; nf=x['Nf']; nm=x['Nm']; c=x['Cf']; u=nf-c
        # Interpola solo los parámetros guardados según la selección lineal vigente.
        af,of,mf,mfas,df,d,am,om,mm,dm = [np.interp(time,years,annual[:,i]) for i in range(1,11)]
        terms_f=np.column_stack((af,-of*u,-mf*u,f['mC']*u,-mfas*c,f['mCAs']*c,-f['muC']*c))
        terms_m=np.column_stack((am,-om*nm,-mm*nm))
        bf=terms_f.sum(1); bm=terms_m.sum(1)
        assert np.max(abs(bf-x['net_f']))<1e-14
        assert np.max(abs(bm-x['net_m']))<1e-14
        idx=np.array([np.argmin(abs(time-y)) for y in years])
        out=np.column_stack((time,nf,nm,c,af,df*u+d*c,bf,am,dm*nm,bm,terms_f[:,1:],terms_m[:,1:]))
        header='year,Nf,Nm,Cf,Af,out_f,net_f,Am,out_m,net_m,minus_Of_U,minus_mf_U,plus_mC_U,minus_mfAs_C,plus_mCAs_C,minus_muC_C,minus_Om_Nm,minus_mm_Nm'
        np.savetxt(OUT/(name+'_annual.csv'),out[idx],delimiter=',',header=header,comments='')
        intf=np.trapezoid(terms_f,time,axis=0); intm=np.trapezoid(terms_m,time,axis=0)
        unit=np.trapezoid(af-df,time); feedback=np.trapezoid(-df*(nf-1),time); cc=np.trapezoid(-(d-df)*c,time)
        # Usa dos mallas guardadas para comprobar la estabilidad de la cuadratura.
        coarse=np.trapezoid(terms_f[::2],time[::2],axis=0)
        summary['scenarios'].append(dict(name=name,integrated_f=dict(zip(('Af','-Of_U','-mf_U','+mC_U','-mfAs_C','+mCAs_C','-muC_C'),map(float,intf))),
            integrated_m=dict(zip(('Am','-Om_Nm','-mm_Nm'),map(float,intm))),
            net_integral_f=float(intf.sum()),net_integral_m=float(intm.sum()),
            final_change_f=float(nf[-1]-nf[0]),final_change_m=float(nm[-1]-nm[0]),
            decomposition_f=dict(unit_population_imbalance=float(unit),population_feedback=float(feedback),CC_excess_exit=float(cc)),
            decomposition_m=dict(unit_population_imbalance=float(np.trapezoid(am-dm,time)),population_feedback=float(np.trapezoid(-dm*(nm-1),time))),
            quadrature_component_change_max=float(abs(intf-coarse).max()),
            max_balance_difference=float(max(abs(bf-x['net_f']).max(),abs(bm-x['net_m']).max()))))
        table=['## '+name,'','| Año | Af | Egreso F | Neto F | Am | Egreso M | Neto M |','|---|---:|---:|---:|---:|---:|---:|']
        table += ['| '+str(int(row[0]))+' | '+' | '.join(f'{row[i]:.9f}' for i in (4,5,6,7,8,9))+' |' for row in out[idx]]
        tables.append('\n'.join(table))
    (OUT/'annual_comparison.md').write_text('# Comparación anual de ingresos y egresos\n\nFlujos normalizados por año, evaluados sobre las trayectorias guardadas.\n\n'+'\n\n'.join(tables)+'\n',encoding='utf-8')
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
    (OUT/'integrity.json').write_text(json.dumps({'unchanged':True,'sha256':hashes},indent=2),encoding='utf-8')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
