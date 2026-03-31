import re

import numpy as np

def cl(x,fmt='0.15g'):
    """Take array or scalar x and convert to string and put on clipboard."""
    if np.isscalar(x):
        if isinstance(x,str):
            set_clipboard(x)
        else:
            set_clipboard(format(x,fmt))
    else:
        set_clipboard(array_to_string(x,fmt=fmt))

def pa():
    """Get string from clipboard. If possible convert to an array."""
    x = get_clipboard()
    try:
        return string_to_array(x)
    except:
        return x

def get_clipboard():
    """Get a string from clipboard."""
    import subprocess
    status,output = subprocess.getstatusoutput("xsel --output --clipboard")
    assert status==0, 'error getting clipboard: '+output
    return output

def set_clipboard(string,target='clipboard'):
    """Send a string to clipboard."""
    if target == 'clipboard':
        pipe=os.popen(r'xsel --input --clipboard','w')
    elif target == 'primary':
        pipe=os.popen(r'xsel --input --primary','w')
    else:
        raise Exception(f"bad target: {target}")
    pipe.write(string)
    pipe.close()

def array_to_string(*arrays,fmt='g',field_sep=' ',record_sep='\n'):
    """Convert array to a string format. Input arrays are concatenatd
    column wise.Nicer output than numpy.array2string, only works on 0,
    1 or 2D arrays. Format fmt can be a single string or a list of
    strings corresponding to each column."""
    a = np.column_stack(arrays)
    ## 0D
    if a.ndim==0: return(format(a[0],fmt))
    ## make 1D array 2D
    if a.ndim==1: a = a.reshape((-1,1))
    ## if fmt is a fmt string expand to list with same length as 2nd D
    ## of array
    if isinstance(fmt,str):
        fmt = fmt.strip()
        fmt = fmt.split()
        ## same fmt for all columsn else must be the same length as
        ## columns
        if len(fmt)==1: fmt = [fmt[0] for t in range(a.shape[1])]
    ## build string and return
    return(record_sep.join(
        [field_sep.join(
            [format(t0,t1) for (t0,t1) in zip(record,fmt)]
        ) for record in a]))

def string_to_array(s,**array_kwargs):
    """Convert string of numbers separated by spaces, tabs, commas, bars,
    and newlines into an array. Empty elements are replaced with NaN
    if tabs are used as separators. If spaces are used then the excess
    is removed, including all leading and trailing spaces."""
    ## remove all data after an '#'
    s,count = re.subn(r' *#[^\n]*\n','\n',s)
    ## replace commas and bars with spaces
    s,count = re.subn(r'[|,]',' ',s)
    ## remove leading and trailing and excess spaces, and leading and
    ## trailing newlines
    s,count = re.subn(' {2,}',' ',s)
    s,count = re.subn(r'^[ \n]+|[ \n]+$','',s)
    # s,count = re.subn(r'^\n+|\n+$','',s)
    s,count = re.subn(r' *\n *','\n',s)
    ## spaces to tabs - split on tabs
    s = s.replace(' ','\t')
    ## split on \n
    s = s.splitlines()
    ## strip whitespace
    s = [t.strip() for t in s]
    ## remove blank lines
    s = [t for t in s if len(t)>0]
    ## split each line on tab, stripping each
    s = [[t0.strip() for t0 in t1.split('\t')] for t1 in s]
    ## convert missing values to NaNs
    for i in range(len(s)):
        if s[i] == []: s[i] = ['NaN']
        for j in range(len(s[i])):
            if s[i][j] == '': s[i][j] = 'NaN'
    ## convert to array of numbers, failing that array of strings
    for dtype in (int,float,complex):
        try:
            s = np.array(s,dtype=dtype,**array_kwargs)
            break
        except ValueError:
            continue
    else:
        s = np.array(s,dtype=str,**array_kwargs)
    ## if 2 dimensional transpose so that columns in text file are first index
    # if s.ndim==2: s=s.transpose()
    ## squeeze to smallest possible ndim
    # return s.squeeze()
    return(s.squeeze())
