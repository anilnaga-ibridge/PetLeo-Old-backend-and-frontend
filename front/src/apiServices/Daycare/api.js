import appConfig from "@/services/appConfig";
import axios from "@axios";


// Get token from storage
let accessToken;

const rawToken = localStorage.getItem('accessToken');

if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
    accessToken = JSON.parse(rawToken);

} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}

export const addNewDayCareTaker = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/careTaker/add/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateDayCareTaker = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/careTaker/update/?id=${data}&userId=${
        userId ?? appConfig.USER_ID
      }`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteDayCareTaker = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/careTaker/delete/?id=${data}&userId=${
        userId ?? appConfig.USER_ID
      }`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllDayCareTakers = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/careTaker/fetchAll/?userId=${userId ?? appConfig.USER_ID}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const switchDayCareTakerStatus = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/careTaker/switch/?userId=${
        userId ?? appConfig.USER_ID
      }`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const addNewDayCareBooking = async (userId, data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/Booking/add/?userId=${
        userId ?? appConfig.USER_ID
      }`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateDayCareBooking = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/Booking/update/?id=${data}&userId=${
        userId ?? appConfig.USER_ID
      }`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteDayCareBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/Booking/delete/?pk=${data}&userId=${
        userId ?? appConfig.USER_ID
      }`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllDayCareBookings = async (data, userId) => {
  try {
    const requestData = { ...data };

    // If the user role is 'subuser', add 'subuserId' to the request data
    if (appConfig.user_role === "subuser") {
      requestData.userId = appConfig.SUBUSER_ID;
      requestData.role_id = appConfig.role_id;
    } else {
      requestData.userId = appConfig.USER_ID;
    }

    const response = await axios.post(
      `/api/auth/Service/Daycare/Booking/fetchAll/`,
      requestData,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const switchDayCareBookingStatus = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Daycare/Booking/switch/?userId=${
        userId ?? appConfig.USER_ID
      }`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};
