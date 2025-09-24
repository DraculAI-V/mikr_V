import React, { useState, useEffect } from "react";
import {
    Typography,
    Grid2, List, ListItem, ListItemIcon, ListItemText,
    Divider, Button,
    Menu,
    MenuItem,
    Container,
} from "@mui/material";
import MoreVertIcon from "@mui/icons-material/MoreVert";
import Navbar from "../components/Navbar";
import BookMarksData from "../assets/sourceData/bookmarksData.json"
import CalendarMonthIcon from '@mui/icons-material/CalendarMonth';

function BookMarks() {

    const [selectedCollection, setSelectedCollection] = useState(null);
    const [anchorEl, setAnchorEl] = useState(null);
    const [selectedBookmark, setSelectedBookmark] = useState(null);

    const handleCollectionClick = (collection) => {
        setSelectedCollection(collection);
    };

    const handleSettingsClick = (event, bookmark) => {
        setAnchorEl(event.currentTarget);
        setSelectedBookmark(bookmark);
    };

    const handleCloseMenu = () => {
        setAnchorEl(null);
        setSelectedBookmark(null);
    };

    const handleDelete = () => {
        console.log('Delete bookmark:', selectedBookmark);
        handleCloseMenu();
    };

    const handleMove = () => {
        console.log('Move bookmark:', selectedBookmark);
        handleCloseMenu();
    };

    const getLastUpdatedDate = (bookmarks) => {
        const dates = bookmarks.map(bookmark => {
            const dateStr = bookmark.date;
            const cleanDateStr = dateStr.replace(/(\d+)(st|nd|rd|th)/, '$1');
            return new Date(cleanDateStr);
        });
        const latestDate = new Date(Math.max(...dates));

        const options = { day: '2-digit', month: 'short', year: 'numeric' };
        const formattedDate = latestDate.toLocaleDateString('en-GB', options).toUpperCase();

        const dateParts = formattedDate.split(' ');
        const formattedWithSpacing = `${dateParts[0]} ${dateParts[1]} ${dateParts[2]}`;

        return formattedWithSpacing;
    };



    const [bookmarkCollection, setBookmarkCollection] = useState(null);

    useEffect(() => {
        setBookmarkCollection(BookMarksData);
    }, []);

    if (!bookmarkCollection) {
        return <div>Loading...</div>;
    }

    return (
        <>
            <Grid2 container direction="column" sx={{ padding: { xs: "1.5rem", md: "2rem" }, paddingBottom: { xs: "0rem", md: "0rem" } }}>
                <Navbar />
            </Grid2>
            <Grid2 container spacing={3} sx={{ marginTop: { xs: "100px", sm: "50px", md: "0px", lg: "0px" } }}>
                <Grid2 item size={{ xs: 12, sm: 12, md: 4 }} sx={{ borderRight: "1px solid #cfcaca", p: 3 }} style={{ position: 'relative' }}>
                    <Typography variant="h4" mb={3}>Collections</Typography>
                    <List style={{ padding: 0 }}>
                        {bookmarkCollection.collections.map((collection, index) => (
                            <div key={index} style={{ marginBottom: '20px' }}>
                                <ListItem
                                    button
                                    onClick={() => handleCollectionClick(collection)}
                                    style={{
                                        border: selectedCollection === collection ? '2px solid #009688' : '1px solid #ccc',
                                        marginBottom: '10px',
                                        padding: '10px',
                                        borderRadius: '10px',
                                        display: 'flex',
                                        flexDirection: 'column',
                                    }}
                                >
                                    <Grid2 container>
                                        <Grid2 item size={{ md: 8 }}>
                                            <div style={{ fontWeight: 'bold' }}>
                                                <ListItemText
                                                    primary={<Typography variant="h6" >{collection.name}</Typography>}
                                                    secondary={
                                                        <p style={{
                                                            margin: '10px 0',
                                                            fontSize: '0.875rem',
                                                            display: '-webkit-box',
                                                            overflow: 'hidden',
                                                            WebkitBoxOrient: 'vertical',
                                                            WebkitLineClamp: 2, // Limit to 2 lines
                                                            textOverflow: 'ellipsis',
                                                        }}>
                                                            {collection.bookmarks[0].paragraph}
                                                        </p>
                                                    }
                                                />
                                            </div>
                                        </Grid2>
                                        <Grid2 item size={{ md: 4 }}>
                                            <div style={{
                                                display: 'flex',
                                                flexDirection: 'column',
                                                alignItems: 'flex-end',
                                                justifyContent: 'center',
                                                width: '100%',
                                                marginTop: '10px',
                                            }}>
                                                <Button
                                                    variant="outlined"
                                                    style={{
                                                        borderRadius: '20px',
                                                        marginBottom: '5px',
                                                        height: '25px',
                                                        width: 'auto',
                                                        fontSize: '12px',
                                                        padding: '0 10px',
                                                        backgroundColor: '#f1f1f1',
                                                        marginBottom: '10px',
                                                    }}
                                                    disabled
                                                >{collection.bookmarks.length} Queries</Button>
                                                <div style={{ fontSize: '10px', color: '#888' }}>
                                                    Last updated: {getLastUpdatedDate(collection.bookmarks)}
                                                </div>
                                            </div>
                                        </Grid2>
                                    </Grid2>
                                </ListItem>
                            </div>
                        ))}
                    </List>
                </Grid2>
                <Grid2 item
                    size={{ xs: 12, sm: 12, md: 8 }}
                    sx={{
                        p: { xs: 1, sm: 2, md: 3 },
                        pr: { xs: 2, sm: 3, md: 20 }
                    }}>
                    <List style={{ padding: 0 }}>
                        <Typography variant="h4" mb={3} sx={{ color: "#00a69c" }}> {selectedCollection ? selectedCollection.bookmarks.length : 0} Queries</Typography>
                        {selectedCollection ? (
                            selectedCollection.bookmarks.map((bookmark, idx) => (
                                <div key={idx} style={{ marginBottom: '20px' }}>
                                    <ListItem
                                        style={{
                                            padding: '10px',
                                            borderBottom: '1px #ccc',
                                            display: 'flex',
                                            flexDirection: 'column',
                                            alignItems: 'flex-start',
                                            position: 'relative',
                                        }}
                                    >
                                        <div
                                            style={{
                                                position: 'absolute',
                                                top: '10px',
                                                right: '5px',
                                                display: 'flex',
                                                flexDirection: 'column',
                                                justifyContent: 'flex-start',
                                            }}
                                        >
                                            <MoreVertIcon onClick={(event) => handleSettingsClick(event, bookmark)} />
                                        </div>
                                        <div style={{ fontWeight: 'bold', marginBottom: '5px' }}>
                                            {bookmark.title}
                                        </div>
                                        <div style={{ marginBottom: '5px' }}>
                                            <p style={{ margin: 0, fontSize: '0.875rem' }}>
                                                {bookmark.paragraph}
                                            </p>
                                        </div>
                                        <div style={{ display: 'flex', alignItems: 'center', fontSize: '0.75rem', color: '#888' }}>
                                            <CalendarMonthIcon fontSize="15px" style={{ marginRight: '5px' }} />
                                            <span>{bookmark.date}</span>
                                        </div>
                                    </ListItem>
                                    <Divider />
                                </div>
                            ))
                        ) : (
                            <Typography variant="body1">Select a collection to view.</Typography>
                        )}
                    </List>
                    <Menu
                        anchorEl={anchorEl}
                        open={Boolean(anchorEl)}
                        onClose={handleCloseMenu}
                    >
                        <MenuItem onClick={handleDelete}>Delete</MenuItem>
                        <MenuItem onClick={handleMove}>Move</MenuItem>
                    </Menu>
                </Grid2>

            </Grid2>
        </>
    );
}

export default BookMarks;
