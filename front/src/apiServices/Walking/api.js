import appConfig from "@/services/appConfig";
import axios from "axios";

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

export const addNewWalkingDuration = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/duration/add/`,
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

export const updateWalkingDuration = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/duration/update/?id=${data}`,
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

export const deleteWalkingDuration = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/duration/delete/?id=${data}`,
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

export const fetchAllWalkingDuration = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/duration/fetchAll/`,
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

export const switchWalkingDuration = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/duration/switch/`,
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

export const addNewWalker = async (data) => {
  try {
    const response = await axios.post(`/api/auth/Service/Walker/add/`, data, 
      {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
    });
    return response;
  } catch (error) {
    return error;
  }
};

export const updateWalker = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walker/update/?id=${data}`,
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

export const deleteWalker = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walker/delete/?id=${data}`,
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

export const fetchAllWalkers = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walker/fetchAll/`,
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

export const switchWalkerStatus = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walker/switch/`,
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

export const addNewWalkingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/booking/add/`,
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

export const updateWalkingBooking = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/booking/update/?id=${data}`,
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

export const deleteWalkingBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Walking/booking/delete/?pk=${data}`,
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

export const fetchAllWalkingBookings = async (data, userId) => {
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
      `/api/auth/Service/Walking/booking/fetchAll/`,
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
