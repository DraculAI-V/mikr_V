// src/utils/navigateHelper.js

let navigate;

export const setNavigator = (navFn) => {
  navigate = navFn;
};

export const navigateTo = (path) => {
  if (navigate) {
    navigate(path);
  } else {
    console.warn("Navigation not initialized yet.");
  }
};
