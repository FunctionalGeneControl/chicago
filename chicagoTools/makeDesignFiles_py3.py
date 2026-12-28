#! /usr/bin/env python
from __future__ import print_function
import getopt
import sys
import random
import fnmatch
import os
from collections import Counter

class Unbuffered(object):
   def __init__(self, stream):
       self.stream = stream
   def write(self, data):
       self.stream.write(data)
       self.stream.flush()
   def __getattr__(self, attr):
       return getattr(self.stream, attr)

sys.stdout = Unbuffered(sys.stdout)

def str2bool(v):
  return v.lower() in ("yes", "true", "t", "1")

minFragLen=-1
maxFragLen=-1
maxLBrownEst = 1.5e6
binsize = 20000
removeB2B=True
removeAdjacent=True
rmapfile = ""
baitmapfile = ""
outfilePrefix = ""
designDir=""

def usage():
  print ("Usage: python makeDesignFiles.py --minFragLen=<n> --maxFragLen=<n>  [--maxLBrownEst=%d] [--binsize=%d] [removeb2b=True] [--removeAdjacent=True]\n\t[--rmapfile=<designDir>/*.rmap]\n\t[--baitmapfile=<designDir>/*.baitmap]\n\t[--designDir=.]\n\t[--outfilePrefix]\n\nminFragLen and maxFragLen no longer have defaults to prevent errors. Our recommended values for these parameters are:\n\tHindIII - 150 and 40000;\n\tDpnII - 75 and 1200, respectively\n\nIf designDir is provided and contains a single <baitmapfile>.baitmap and <rmapfile>.rmap, these will be used unless explicitly specified.\nLikewise, the output files will be saved in the designDir unless explicitly specified." % (maxLBrownEst, binsize))


try:
  opts, args = getopt.getopt(sys.argv[1:], 'm:x:l:b:Bjr:f:o:d:', \
['minFragLen=', 'maxFragLen=', 'maxLBrownEst=', 'binsize=', 'removeb2b=', 'removeAdjacent=', 'rmapfile=', 'baitmapfile=', 'outfilePrefix=', 'designDir='])
except getopt.GetoptError:
  usage()
  sys.exit(120)

for opt, arg in opts:
  if opt in ('--minFragLen', '-m'):
    minFragLen = int(arg)
  elif opt in ('--maxFragLen', '-x'):
    maxFragLen = int(arg)
  elif opt in ('--maxLBrownEst', '-l'):
    maxLBrownEst = int(arg)
  elif opt in ('--binsize', '-b'):
    binsize = int(arg)
  elif opt == '--removeb2b':
    removeB2B = str2bool(arg)
  elif opt == '--removeAdjacent':
    removeAdjacent = str2bool(arg)
  elif opt == '-B':
    removeB2B = True
  elif opt == '-j':
    removeAdjacent = True
  elif opt in ('--rmapfile', '-r'):
    rmapfile = arg
  elif opt in ('--baitmapfile', '-f'):
    baitmapfile = arg
  elif opt in ('--outfilePrefix', '-o'):
    outfilePrefix = arg
  elif opt in ('--designDir', '-d'):
    designDir = arg


if minFragLen==-1 or maxFragLen==-1:
   print ("--minFragLen and --maxFragLen need to be defined explicitly. Our recommended values for these parameters are:\nHindIII - 150 and 40000 bps;\nDpnII - 75 and 1200 bps, respectively")
   usage()
   sys.exit(1)

if designDir != "":
  if os.path.isdir(designDir):
    print("\nUsing designDir %s" % designDir);
  else:
    print("\nError: designDir does not exist.\n");
    usage()
    sys.exit(1)
else:
  designDir = "."

if baitmapfile == "":
  files = os.listdir(designDir)
  whichFiles = []
  for file in files:
    if fnmatch.fnmatch(file, '*.baitmap'):
        whichFiles.append(file)
  if len(whichFiles)==1:
    baitmapfile=os.path.join(designDir, whichFiles[0])
    print("Located baitmapfile %s in %s" % (whichFiles[0], designDir))
  else:
    print("\nError: could not unambiguously locate baitmapfile in designDir.\n")
    usage()
    sys.exit(1)

if rmapfile == "":
  files = os.listdir(designDir)
  whichFiles = []
  for file in files:
    if fnmatch.fnmatch(file, '*.rmap'):
        whichFiles.append(file)
  if len(whichFiles)==1:
    rmapfile=os.path.join(designDir, whichFiles[0])
    print("Located rmapfile %s in %s" % (whichFiles[0], designDir))
  else:
    print("\nError: could not unambiguously locate rmapfile in designDir.\n")
    usage()
    sys.exit(1)

if outfilePrefix == "":
  # The common file name for all output files, which will be different by extension
  filename = os.path.splitext(os.path.basename(rmapfile))[0]
  outfilePrefix = os.path.join(designDir,filename)

print("Using options:\n\tminFragLen=%d, maxFragLen=%d, maxLBrownEst=%d, binsize=%d, removeb2b=%r, removeAdjacent=%r\n\trmapfile=%s\n\tbaitmapfile=%s\n\toutfilePrefix=%s\n" \
% (minFragLen, maxFragLen, maxLBrownEst, binsize, removeB2B, removeAdjacent, rmapfile, baitmapfile, outfilePrefix))

a = open(rmapfile)
print("Reading rmap....")
chr = []
st = []
end = []
id = []
r_row = set()
for line in a:
  line = line.strip()
  r_row.add(line)
  l = line.split("\t")
  if len(l)!=4:
    print("Error: rmap file should have 4 columns: <chr> <start> <end> <id>. Got %d:" % len(l))
    print(l)
    sys.exit(0)
  chr.append(l[0])
  st.append(int(l[1]))
  end.append(int(l[2]))
  id.append(int(l[3]))
a.close()

if len(set(id)) != len(id):
  z = [k for k,v in list(Counter(id).items()) if v>1]
  print("Error: duplicate IDs found in rmap:")
  print(z)
  print("Exiting...\n")
  sys.exit(1)

b = open(baitmapfile)
print("Reading baitmap...")
bid = []
for line in b:
  line = line.strip()
  l = line.split("\t")
  if len(l)!=5:
    print("Error: baitmap file should have 5 columns: <chr> <start> <end> <id> <annotation>. Got %d:" % len(l))
    print(l)
    sys.exit(1)
  if "\t".join(l[0:4]) not in r_row:
    print("Error - the following entry in baitmapfile is not found in rmap:")
    print(l[0:4])
    print("Exiting...\n")
    sys.exit(1)
  bid.append(int(l[3]))
b.close()

del r_row

bid0 = bid
bid = set(bid)

if len(bid) != len(bid0):
  z = [k for k,v in list(Counter(bid0).items()) if v>1]
  print("Error: duplicate IDs found in baitmap:")
  print(z)
  print("Exiting...\n")
  sys.exit(1)

del bid0

print("Sorting rmap...")

n_frags = len(st)
order = sorted(range(n_frags), key=lambda idx: (chr[idx], st[idx]))
chr = [chr[idx] for idx in order]
st = [st[idx] for idx in order]
end = [end[idx] for idx in order]
id = [id[idx] for idx in order]
del order

mid = [(st[k] + end[k]) // 2 for k in range(n_frags)]
flen = [end[k] - st[k] for k in range(n_frags)]
is_bait = [fid in bid for fid in id]
n_bins = int(round(float(maxLBrownEst) // binsize))

### make NPerBinFile

npbfile = outfilePrefix+".npb"
npb = open(npbfile, "wt")
npb.write("#\tminFragLen=%d\tmaxFragLen=%d\tmaxLBrownEst=%d\tbinsize=%d\tremoveb2b=%r\tremoveAdjacent=%r\trmapfile=%s\tbaitmapfile=%s\n" % \
(minFragLen, maxFragLen, maxLBrownEst, binsize, removeB2B, removeAdjacent, rmapfile, baitmapfile))

poefile = outfilePrefix+".poe"
poe = open(poefile, "wt")
poe.write("#\tminFragLen=%d\tmaxFragLen=%d\tmaxLBrownEst=%d\tbinsize=%d\tremoveb2b=%r\tremoveAdjacent=%r\trmapfile=%s\tbaitmapfile=%s\n" % \
(minFragLen, maxFragLen, maxLBrownEst, binsize, removeB2B, removeAdjacent, rmapfile, baitmapfile))

print("\nCreating .npb and .poe files...")

print("Looping through baits...")

for i in range(n_frags):
  if not is_bait[i]:
    continue

  n = [0] * n_bins
  chr_i = chr[i]
  mid_i = mid[i]
  id_i = id[i]
  poe_lines = []

  j_start = i - 2 if removeAdjacent else i - 1
  for j in range(j_start, 0, -1):
    if chr[j] != chr_i:
      break
    if removeB2B and is_bait[j]:
      continue
    fl = flen[j]
    if fl < minFragLen or fl > maxFragLen:
      continue
    d = mid_i - mid[j]
    if d >= maxLBrownEst:
      break
    n[d // binsize] += 1
    poe_lines.append("%d\t%d\t%d\n" % (id_i, id[j], d))

  j_start = i + 2 if removeAdjacent else i + 1
  for j in range(j_start, n_frags):
    if chr[j] != chr_i:
      break
    if removeB2B and is_bait[j]:
      continue
    fl = flen[j]
    if fl < minFragLen or fl > maxFragLen:
      continue
    d = mid[j] - mid_i
    if d >= maxLBrownEst:
      break
    n[d // binsize] += 1
    poe_lines.append("%d\t%d\t%d\n" % (id_i, id[j], d))

  if poe_lines:
    poe.writelines(poe_lines)
  npb.write("%d\t%s\n" % (id_i, "\t".join(map(str, n))))

  if i % 100 == 0:
    print("%d " % i, end=" ")

npb.close()
poe.close()

### make NBaitsPerBinFile

print("\nCreating .nbpb file - this will take a while...")

print("Looping through other ends...")

outfile = outfilePrefix+".nbpb"
of = open(outfile, "wt")
of.write("#\tmaxLBrownEst=%d\tbinsize=%d\trmapfile=%s\tbaitmapfile=%s\n" % (maxLBrownEst, binsize, rmapfile, baitmapfile))

# Group fragments by chromosome and sweep a two-pointer window over baits only: O(N_frags * W_baits)
chr_start = 0
min_idx_sep = 2 if removeAdjacent else 1
while chr_start < n_frags:
  chr_name = chr[chr_start]
  chr_end = chr_start + 1
  while chr_end < n_frags and chr[chr_end] == chr_name:
    chr_end += 1

  bait_idxs = [k for k in range(chr_start, chr_end) if is_bait[k]]
  bait_mids = [mid[k] for k in bait_idxs]
  n_baits_chr = len(bait_idxs)

  left = 0
  right = 0
  out_buf = []
  for i in range(chr_start, chr_end):
    mid_i = mid[i]
    lo_mid = mid_i - maxLBrownEst
    hi_mid = mid_i + maxLBrownEst
    while left < n_baits_chr and bait_mids[left] <= lo_mid:
      left += 1
    while right < n_baits_chr and bait_mids[right] < hi_mid:
      right += 1

    n = [0] * n_bins
    for b in range(left, right):
      bj = bait_idxs[b]
      if bj < i:
        if bj == 0 or (i - bj) < min_idx_sep:
          continue
        d = mid_i - bait_mids[b]
      elif bj > i:
        if (bj - i) < min_idx_sep:
          continue
        d = bait_mids[b] - mid_i
      else:
        continue
      if d < maxLBrownEst:
        n[d // binsize] += 1

    out_buf.append("%d\t%s\n" % (id[i], "\t".join(map(str, n))))
    if len(out_buf) >= 4096:
      of.writelines(out_buf)
      out_buf.clear()

    if i % 1000 == 0:
      print("%d " % i, end=' ')

  if out_buf:
    of.writelines(out_buf)
  chr_start = chr_end

of.close()

print("\nAll done!")

