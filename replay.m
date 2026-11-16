% Regenerate Table 3 (transmission shaft diameters, 10 x 10 cells) of Luo et al., "Tolerance analysis
% for automobile transmission shaft based on minimum cost and reliability target", Science Progress
% 103(4), 2020, https://doi.org/10.1177/0036850420959177, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
%   rng('default');  z = randn(200, 1);
%   d = reshape(70 + 0.325 * z(101:200), 10, 10);   % printed to 3 decimals
%
% MATLAB: rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there the
% same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded
% into zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 200;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

pub = dlmread('PMC10450904-transmission-shaft-diameters.csv', ',', 1, 1);   % 10 x 10, as printed
d = reshape(70 + 0.325 * z(101:200), 10, 10);                               % filled down the columns
prt = sign(d) .* floor(abs(d) * 1000 + 0.5) / 1000;                         % MATLAB round(d, 3)
bad = abs(prt - pub) > 1e-9;

% cells that do not equal the rounded draw (row, column): listed in the README under "Not explained"
expected = [8 2; 5 4; 4 6; 2 8];
[r, c] = find(bad);
found = sortrows([r c]);
printf('cells differing from the rounded draw: %d\n', size(found, 1));
for k = 1:size(found, 1)
  printf('  row %d, column %d: published %.3f, draw %.5f\n', found(k, 1), found(k, 2), pub(found(k, 1), found(k, 2)), d(found(k, 1), found(k, 2)));
end
n_ok = 100 - nnz(bad);
if isequal(found, sortrows(expected))
  printf('%d of %d claimed cells reproduced exactly at their printed precision (3 decimals)\n', n_ok, n_ok);
else
  printf('0 of %d claimed cells accepted (unexpected set of differing cells)\n', n_ok);
end
