import sys, highspy, numpy as np
sys.path.insert(0,'/tmp/rev32/code'); from rev32 import build, P
N=int(sys.argv[1]); par=int(sys.argv[2])
ms,sets=build(N,par); offs=list(sets)
h=highspy.Highs(); h.setOptionValue("output_flag",False); h.setOptionValue("time_limit",240.0); h.setOptionValue("threads",1)
for c in offs: h.addVar(0,1); 
h.changeColsIntegrality(len(offs),np.arange(len(offs),dtype=np.int32),np.array([highspy.HighsVarType.kInteger]*len(offs)))
h.changeColsCost(len(offs),np.arange(len(offs),dtype=np.int32),np.ones(len(offs)))
for m in ms:
    idx=[i for i,c in enumerate(offs) if P[m+c]]
    h.addRow(1,highspy.kHighsInf,len(idx),np.array(idx,dtype=np.int32),np.ones(len(idx)))
h.run(); info=h.getInfo()
print(N,par,h.modelStatusToString(h.getModelStatus()),"obj",info.objective_function_value,"bound",info.mip_dual_bound)
