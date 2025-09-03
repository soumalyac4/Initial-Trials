#!/usr/bin/python

'''
Copyleft 2014, Qiyun Zhu.

This script takes a list of protein accession or GI numbers, looks up their
corresponding DNA sequences from the NCBI server, and download them. It is
a handy tool for quick sequence sampling.

Usage: python Prot2DNA.py protein.txt > DNA.txt

The input file "protein.txt" should contain one accession / GI per line.

'''

import re
import urllib
import fileinput

prots = [];
for line in fileinput.input():
	line = line.rstrip('\r\n')
	prots.append(line)

for i in range(len(prots)):
	f = urllib.urlopen("http://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=protein&rettype=gb&id=" + prots[i])
	for line in f.read().split('\n'):
 		m = re.search(r'coded_by=\"(.+)\"$', line);
		if m is not None:
			target = m.group(1)
			accn = ""
			start = 0
			end = 0
			rc = False
			seq = ""
			m = re.search(r'^(.+):(\d+)\.\.(\d+)$', target)
			if m is not None:
				accn = m.group(1)
				start = m.group(2)
				end = m.group(3)
			else:
				m = re.search(r'^complement\((.+):(\d+)\.\.(\d+)\)$', target)
				if m is not None:
					accn = m.group(1)
					start = m.group(2)
					end = m.group(3)
					rc = True
			f = urllib.urlopen("http://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nucleotide&rettype=fasta&id=" + accn + "&from=" + str(start) + "&to=" + str(end))
			for row in f.read().split('\n'):
				if len(row) == 0:
					continue;
				if row[0] == ">":
					continue;
				seq += row;
			if rc == True:
				revseq = seq[::-1]
				rcseq = ""
				d = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}
				for char in revseq:
					rcseq += d[char]
				seq = rcseq
			print ">" + prots[i] + "|" + target + "\n" + seq
