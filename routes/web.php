<?php

use App\Http\Controllers\PetitionController;
use App\Http\Controllers\ProfileController;
use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

Route::get('/dashboard', function () {
    return view('dashboard');
})->middleware(['auth', 'verified'])->name('dashboard');

Route::middleware('auth')->group(function () {
    Route::get('/profile', [ProfileController::class, 'edit'])->name('profile.edit');
    Route::patch('/profile', [ProfileController::class, 'update'])->name('profile.update');
    Route::delete('/profile', [ProfileController::class, 'destroy'])->name('profile.destroy');
});




/*
|--------------------------------------------------------------------------
| Web Routes
|--------------------------------------------------------------------------
*/


Route::get('/', [\App\Http\Controllers\PagesController::class, 'home'])->name('home');

/* Peticiones */
Route::get('/petitions', [PetitionController::class, 'index'])->name('petitions.index');

Route::get('/mypetitions', [PetitionController::class, 'mine'])->name('petitions.mine');
Route::get('/petitions/create', [PetitionController::class, 'create'])->name('petitions.create')->middleware('auth');
Route::post('/petitions', [PetitionController::class, 'store'])->name('petitions.store');
Route::get('/petitions/{id}', [PetitionController::class, 'show'])->name('petitions.show');
Route::get('/petitions/{id}/edit', [PetitionController::class, 'edit'])->name('petitions.edit')->middleware('auth');
Route::put('/petitions/{id}', [PetitionController::class, 'update'])->name('petitions.update')->middleware('auth');
Route::delete('/petitions/{id}', [PetitionController::class, 'destroy'])->name('petitions.destroy');


// Actualizar foto perfil
Route::post('/profile/avatar', [ProfileController::class, 'updateAvatar'])
    ->name('profile.avatar')
    ->middleware('auth');
Route::post('/petitions/{id}/sign', [PetitionController::class, 'sign'])
    ->middleware('auth')
    ->name('petitions.sign');
Route::delete('/mypetitions/delete', [PetitionController::class, 'bulkDelete'])
    ->name('petitions.bulkDelete');

Route::get('/mis-firmas', [PetitionController::class, 'mySignatures'])
    ->middleware('auth')
    ->name('petitions.mySignatures');


require __DIR__.'/auth.php';
