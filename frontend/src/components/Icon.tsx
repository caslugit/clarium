const paths = {
  whatsapp: "M4 17a9 9 0 1 1 3 3l-5 2z M8 7q-2 3 2 7t7 2l-3-2-1 1q-3-1-4-4l1-1-1-3z",
  sms: "M5 4h14q2 0 2 2v10q0 2-2 2H9l-6 4V6q0-2 2-2z M8 11h.1m3.9 0h.1m3.9 0h.1",
  email: "M3 5h18v14H3z M3 6l9 7 9-7",
  url: "M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-2 2 M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l2-2",
  message: "M4 5h16M4 10h12M4 15h16M4 20h9",
  help: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M9 9a3 3 0 1 1 5 2l-2 2v1m0 3h.01",
  search: "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0 M15 15l6 6",
  paste: "M9 5H5v16h14V5h-4M9 3h6v4H9z",
  close: "M6 6l12 12M6 18 18 6",
  lock: "M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3m-4 5v2",
  arrow: "M5 12h14m-6-6 6 6-6 6",
  warning: "M12 3 2 21h20z M12 10v4m0 3h.01",
  check: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M8 12l3 3 5-6",
};
export function Icon({name}: {name: keyof typeof paths}) {
  return <svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d={paths[name]}/></svg>;
}
