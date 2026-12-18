// Light/dark theme mode (System, Light, Dark, Karix).
// CUSTOM: moved verbatim from Settings/General.svelte so Settings › Appearance owns the picker.
import { theme } from '$lib/stores';
import { applyThemeColors } from '$lib/utils/theme';

const themes = ['dark', 'light', 'oled-dark', 'her', 'karix'];

export const applyTheme = (_theme: string) => {
	if (_theme === 'her') _theme = 'system'; // Her was removed upstream in v0.14.1
	let themeToApply =
		_theme === 'oled-dark'
			? 'dark'
			: _theme === 'her'
				? 'light her'
				: _theme === 'karix'
					? 'dark karix'
					: _theme;

	if (_theme === 'system') {
		themeToApply = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
	}

	['--color-gray-800', '--color-gray-850', '--color-gray-900', '--color-gray-950'].forEach(
		(property) => document.documentElement.style.removeProperty(property)
	);

	if (themeToApply === 'dark' && !_theme.includes('oled')) {
		document.documentElement.style.setProperty('--color-gray-800', '#333');
		document.documentElement.style.setProperty('--color-gray-850', '#262626');
		document.documentElement.style.setProperty('--color-gray-900', '#171717');
		document.documentElement.style.setProperty('--color-gray-950', '#0d0d0d');
	}

	themes
		.filter((e) => e !== themeToApply)
		.forEach((e) => {
			e.split(' ').forEach((e) => {
				document.documentElement.classList.remove(e);
			});
		});

	themeToApply.split(' ').forEach((e) => {
		document.documentElement.classList.add(e);
	});

	const metaThemeColor = document.querySelector('meta[name="theme-color"]');
	if (metaThemeColor) {
		if (_theme.includes('system')) {
			const systemTheme = window.matchMedia('(prefers-color-scheme: dark)').matches
				? 'dark'
				: 'light';
			console.log('Setting system meta theme color: ' + systemTheme);
			metaThemeColor.setAttribute('content', systemTheme === 'light' ? '#ffffff' : '#171717');
		} else {
			console.log('Setting meta theme color: ' + _theme);
			metaThemeColor.setAttribute(
				'content',
				_theme === 'dark'
					? '#171717'
					: _theme === 'oled-dark'
						? '#000000'
						: _theme === 'her'
							? '#983724'
							: _theme === 'karix'
								? '#06133a'
								: '#ffffff'
			);
		}
	}

	applyThemeColors(); // custom background/text colours for the new mode (Settings › General)

	if (typeof window !== 'undefined' && (window as any).applyTheme) {
		(window as any).applyTheme();
	}

	if (_theme.includes('oled')) {
		document.documentElement.style.setProperty('--color-gray-800', '#101010');
		document.documentElement.style.setProperty('--color-gray-850', '#050505');
		document.documentElement.style.setProperty('--color-gray-900', '#000000');
		document.documentElement.style.setProperty('--color-gray-950', '#000000');
		document.documentElement.classList.add('dark');
	}

	console.log(_theme);
};

export const setThemeMode = (_theme: string) => {
	theme.set(_theme);
	localStorage.setItem('theme', _theme);
	applyTheme(_theme);
};
