% Regenerate Table 3 ("Transmission shaft diameters") of Luo, Liu, Wang, Yu & Yang, Science Progress
% 103(4), 2020, doi 10.1177/0036850420959177, from MATLAB's default random stream.
%
%   rng('default'); z = randn(200, 1);
%   d(r, c) = 70 + 0.325 * z(100 + 10*(c-1) + r)        % MATLAB 1-based; 0-based stream position 100 + 10*(c-1) + (r-1)
%
% Runs in MATLAB (its own randn) and in GNU Octave, whose randn is a different algorithm, so there
% the same MATLAB recipe is rebuilt from the Mersenne Twister state in mt19937_seed5489_state.txt
% (zig_randn_from_state.m).  Prints a last line "N of N claimed cells reproduced ...".
here = fileparts(mfilename('fullpath'));
if isempty(here), here = '.'; end
data = dlmread(fullfile(here, 'Science-Progress-2020-PMC10450904-10.1177--0036850420959177-transmission-shaft-diameters.csv'), ',', 1, 1);
if exist('OCTAVE_VERSION', 'builtin')
  addpath(here);
  z = zig_randn_from_state(200, fullfile(here, 'mt19937_seed5489_state.txt'));
else
  rng('default');
  z = randn(200, 1);
end
mu = 70; sd = 0.325;
notrep = [8 2; 5 4; 4 6; 2 8];            % (row, column): printed 0.0006-0.0008 below the generated value
ok = 0; n = 0; unexpected = 0;
for c = 1:10
  for r = 1:10
    g = mu + sd * z(100 + 10*(c-1) + r);
    d = data(r, c) - g;
    isnot = any(all(notrep == [r c], 2));
    if isnot
      printf('not reproduced: row %d, column %d: published %.3f, generated %.4f, diff %.2e\n', r, c, data(r, c), g, d);
      if abs(d) <= 0.0005 + 1e-12, unexpected = unexpected + 1; end
    else
      n = n + 1;
      if abs(d) <= 0.0005 + 1e-12, ok = ok + 1; else, unexpected = unexpected + 1; end
    end
  end
end
printf('%d of %d claimed cells reproduced exactly at their printed precision (3 decimals)\n', ok, n);
if unexpected > 0, exit(1); end
