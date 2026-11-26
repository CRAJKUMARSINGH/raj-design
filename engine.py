"""Experimental legacy workbook evaluator. Not a certified bridge design engine."""
import argparse,json,math
from pathlib import Path
import formulas
from formulas.functions import get_functions
from formulas.functions.math import wrap_ufunc, xround
from formulas.tokens.operand import XlError
from openpyxl import load_workbook


def excel_boundary_ceil(scaled):
    """Treat two binary steps above a positive integer as boundary noise.

    Excel 15 rounds the observed SOM scaled boundary cases down to that
    integer. Preserve away-from-zero rounding for larger residuals.
    """
    lower = math.floor(scaled)
    if lower > 0 and scaled - lower <= 2 * math.ulp(scaled):
        return lower
    return math.ceil(scaled)


def excel_roundup(value, places):
    return xround(value, places, func=excel_boundary_ceil)


get_functions()["ROUNDUP"] = wrap_ufunc(excel_roundup)


def calculate(path,overrides,*,typed=False):
 w=load_workbook(path); model=formulas.ExcelModel().loads(str(path)).finish(); inputs={}
 for key,value in overrides.items():
  sheet,cell=key.rsplit('!',1); c=w[sheet][cell]
  if c.data_type=='f' or not isinstance(c.value,(int,float)) or isinstance(c.value,bool): raise ValueError('Only existing numeric constants may be overridden: '+key)
  if not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value): raise ValueError('Finite numeric input required')
  matches=[k for k in model.dsp.nodes if k.upper().endswith(']'+sheet.upper()+"'!"+cell.upper())]
  if len(matches)!=1: raise ValueError('Input not uniquely resolved: '+key)
  inputs[matches[0]]=value
 solution=model.calculate(inputs=inputs); result={}
 for k,v in solution.items():
  array = getattr(v, 'value', None)
  if getattr(array, 'size', 0) == 1:
   scalar = array.item()
   if typed and not isinstance(scalar, XlError):
    if isinstance(scalar, (bool, str, int)) or isinstance(scalar, float) and math.isfinite(scalar):
     result[k] = scalar
   elif not typed:
    result[k] = str(scalar)
  elif not typed:
   result[k] = str(v)
 return result


def sheet_values(path, raw):
    prefix = f"'[{path.name}]".upper()
    workbook = load_workbook(path, read_only=True)
    try:
        titles = {s.upper(): s for s in workbook.sheetnames}
    finally:
        workbook.close()
    values = {}
    for key, value in raw.items():
        if key.upper().startswith(prefix) and "'!" in key[len(prefix):]:
            title, address = key[len(prefix):].rsplit("'!", 1)
            if title.upper() in titles and address.isalnum():
                values[titles[title.upper()], address] = value
    return values
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('workbook',type=Path);p.add_argument('--inputs',type=Path);p.add_argument('--output',type=Path,default=Path('results.json'));a=p.parse_args(); r=calculate(a.workbook,json.loads(a.inputs.read_text()) if a.inputs else {});a.output.write_text(json.dumps(r,indent=2));print('Experimental results:',len(r),'nodes; NOT approved for design.')
