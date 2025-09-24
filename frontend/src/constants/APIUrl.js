const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || '';

const API_BASE_URL_1 = process.env.REACT_APP_API_BASE_URL1 || '';

const API_BASE_URL_2 = process.env.REACT_APP_API_BASE_URL2 || '';

const API_BASE_URL_3 = process.env.REACT_APP_API_BASE_URL3 || '';

const API_BASE_URL_4= process.env.REACT_APP_API_BASE_URL4 || '';

// ----------------AUTHENTICATION SERVICES---------------------------------

export const LOGIN = `${API_BASE_URL}/api/auth/login`;

export const VERIFY = `${API_BASE_URL}/api/auth/verify`;

export const REGISTER = `${API_BASE_URL}/api/user/register`;

export const FORGOT_PASSWORD = `${API_BASE_URL}/z/forgot-password`;

export const RESET_PASSWORD = `${API_BASE_URL}/z/reset-password`;

export const LOGOUT = `${API_BASE_URL}/api/auth/logout`;

export const REFRESH=`${API_BASE_URL}/api/auth/refresh`;

// ----------------------------CHATBOT SERVICES----------------------------

export const CHATBOT_QUERY = `${API_BASE_URL_3}/api/chatbot/query`

// export const CHATBOT_QUERY=`/chatbot/query`

export const FETCH_ANS_DB = `${API_BASE_URL_2}/api/question/module_answer`

export const SAVE_QUESTIONS = `${API_BASE_URL_2}/api/question/save_user_question`;  //backen is saving not required

export const FETCH_MODULES = `${API_BASE_URL_2}/api/question/modules`

export const SCRAPE_EXTERNALSOURCES = `${API_BASE_URL_3}/api/chatbot/scrape`;

export const OPEN_DOC = `${API_BASE_URL_3}/api/chatbot/file`;

export const WEBSITES = `${API_BASE_URL_4}/websites`;


// --------------------DMS SERVICES--------------------------------------------


export const FETCH_LIST_FOLDER = `${API_BASE_URL_1}/api/dms/list-folder`;

export const DELETE_BY_NAME = `${API_BASE_URL_1}/api/dms/delete-by-name`;

export const FILE_METADATA = `${API_BASE_URL_1}/api/dms/file-metadata`;

export const DELETE_METADATA_FIELD = `${API_BASE_URL_1}/api/dms/delete-metadata-field`;

export const UPDATE_METADATA_FIELD = `${API_BASE_URL_1}/api/dms/update-data`;

// export const UPDATE_METADATA_FIELD=`http://192.168.1.33:8700/api/dms/update-data`;


// -----------------------------------SIDEBAR SERVICES------------------------------


export const SIDEBAR_LIST = `${API_BASE_URL_2}/api/question/module_questionByDate`;

export const SESSION_START = `${API_BASE_URL_2}/api/question/start_session`;


export const NUM_VISITED=`${API_BASE_URL}/api/auth/num_visited`;

export const NUM_LOGGEDIN=`${API_BASE_URL}/api/auth/num_loggedin`;


export const DELETE_CHAT=`${API_BASE_URL_2}/api/question/delete_chat`;
